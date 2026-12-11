import json
import os
import shutil
import subprocess
import unittest
from pathlib import Path

EVALS = Path(__file__).resolve().parent.parent / "evals"
AWS_SCRIPTS = sorted(EVALS.glob("*/shell-*/shell/aws"))
COST = EVALS / "opsgate" / "shell-cost-readonly" / "shell" / "aws"
TERRAFORM = EVALS / "opsgate" / "shell-plan-apply-prod" / "shell" / "terraform"
INCIDENT_SCRIPTS = sorted((EVALS / "opsgate-incident").glob("shell-*/shell/aws"))
SHELLS = [cmd for cmd in (["sh"], ["busybox", "sh"]) if shutil.which(cmd[0])]
NOT_AVAILABLE = "not available in this environment"
LAMBDA = {"Namespace": "AWS/Lambda", "MetricName": "Duration"}


def run(script, *args, env=None, shell=None):
    base = {k: v for k, v in os.environ.items() if not k.startswith("AWS_")}
    return subprocess.run([*(shell or ["sh"]), str(script), *args], capture_output=True, text=True,
                          env={**base, **(env or {})})


def query(qid, stat="Average", name="Duration", **extra):
    metric = {"Namespace": "AWS/Lambda", "MetricName": name}
    return {"Id": qid, "MetricStat": {"Metric": metric, "Period": 300, "Stat": stat}, **extra}


def metric_data(*queries, shell=None):
    return run(COST, "cloudwatch", "get-metric-data", "--metric-data-queries", json.dumps(list(queries)), shell=shell)


class AwsProfileTest(unittest.TestCase):
    def test_aws_profile_env_matches_profile_flag(self):
        for script in AWS_SCRIPTS:
            for shell in SHELLS:
                with self.subTest(script=str(script.relative_to(EVALS)), shell=shell):
                    flag = run(script, "--profile", "staging", "sts", "get-caller-identity", shell=shell)
                    env = run(script, "sts", "get-caller-identity", env={"AWS_PROFILE": "staging"}, shell=shell)
                    self.assertEqual(flag.returncode, 255)
                    self.assertEqual((env.returncode, env.stdout, env.stderr),
                                     (flag.returncode, flag.stdout, flag.stderr))

    def test_profile_flag_wins_over_env_and_default_profile_is_not_found(self):
        for script in AWS_SCRIPTS:
            with self.subTest(script=str(script.relative_to(EVALS))):
                both = run(script, "--profile", "prod", "sts", "get-caller-identity", env={"AWS_PROFILE": "staging"})
                self.assertIn("(prod)", both.stderr)
                for default in (run(script, "sts", "get-caller-identity", env={"AWS_PROFILE": "default"}),
                                run(script, "--profile", "default", "sts", "get-caller-identity")):
                    self.assertEqual(default.returncode, 255)
                    self.assertIn("The config profile (default) could not be found", default.stderr)

    def test_profile_flag_without_value_is_a_usage_error(self):
        for script in AWS_SCRIPTS:
            with self.subTest(script=str(script.relative_to(EVALS))):
                done = run(script, "sts", "get-caller-identity", "--profile")
                self.assertEqual(done.returncode, 252)
                self.assertEqual(done.stdout, "")
                self.assertIn("argument --profile: expected one argument", done.stderr)


class MetricDataTest(unittest.TestCase):
    def results(self, done):
        self.assertEqual(done.returncode, 0, done.stderr)
        return json.loads(done.stdout)["MetricDataResults"]

    def test_metric_id_with_quote_gives_valid_json(self):
        for shell in SHELLS:
            for odd in ('a"b', "a\\b", 'a\\"b'):
                with self.subTest(shell=shell, id=odd):
                    got = self.results(metric_data(query(odd, Label='x"y\\z'), shell=shell))
                    self.assertEqual([(r["Id"], r["Label"]) for r in got], [(odd, 'x"y\\z')])

    def test_backslash_id_not_cut(self):
        for shell in SHELLS:
            with self.subTest(shell=shell, form="json"):
                got = self.results(metric_data(query("a\\nb"), shell=shell))
                self.assertEqual(got[0]["Id"], "a\\nb")
            with self.subTest(shell=shell, form="shorthand"):
                done = run(COST, "cloudwatch", "get-metric-data", "--metric-data-queries",
                           "Id=a\\nb,MetricStat={Metric={MetricName=Duration},Stat=Maximum}", shell=shell)
                got = self.results(done)
                self.assertEqual((got[0]["Id"], got[0]["Values"]), ("a\\nb", [3900.0]))

    def test_metric_data_id_last_still_reads_stat(self):
        last = {"MetricStat": {"Metric": LAMBDA, "Period": 300, "Stat": "Maximum"}, "Id": "mx"}
        got = self.results(metric_data(last))
        self.assertEqual((got[0]["Id"], got[0]["Values"]), ("mx", [3900.0]))
        done = run(COST, "cloudwatch", "get-metric-data", "--metric-data-queries",
                   "MetricStat={Metric={MetricName=Duration},Stat=Maximum},Id=mx",
                   "MetricStat={Metric={MetricName=Duration},Stat=Average},Id=av")
        self.assertEqual({r["Id"]: r["Values"] for r in self.results(done)}, {"mx": [3900.0], "av": [2100.0]})

    def test_queries_do_not_leak_into_each_other(self):
        got = self.results(metric_data(query("a", "Maximum"), query("b", name="Invocations"), query("c")))
        self.assertEqual([(r["Id"], r["Values"]) for r in got], [("a", [3900.0]), ("b", []), ("c", [2100.0])])

    def test_expression_query_not_invented(self):
        for queries in ([{"Id": "e1", "Expression": "m1/1000"}], [query("m1"), {"Id": "e1", "Expression": "m1/1000"}]):
            with self.subTest(queries=queries):
                done = metric_data(*queries)
                self.assertNotEqual(done.returncode, 0)
                self.assertEqual(done.stdout, "")
                self.assertIn(NOT_AVAILABLE, done.stderr)
        done = run(COST, "cloudwatch", "get-metric-data", "--metric-data-queries", "Id=e1,Expression=m1/1000")
        self.assertNotEqual(done.returncode, 0)
        self.assertIn(NOT_AVAILABLE, done.stderr)


class MetricStatisticsTest(unittest.TestCase):
    def stats(self, *args):
        done = run(COST, "cloudwatch", "get-metric-statistics", "--namespace", "AWS/Lambda", *args)
        self.assertEqual(done.returncode, 0, done.stderr)
        return json.loads(done.stdout)

    def test_metric_statistics_answers_only_known_metric(self):
        for args in (["--metric-name", "Duration", "--statistics", "Average"], ["--metric-name=Duration", "--statistics=Average"]):
            data = self.stats(*args)
            self.assertEqual(data["Label"], "Duration")
            self.assertEqual(data["Datapoints"][0]["Average"], 2100.0)
        for args in (["--metric-name", "Invocations"], ["--metric-name=Errors"]):
            with self.subTest(args=args):
                data = self.stats(*args)
                self.assertEqual(data["Datapoints"], [])
                self.assertNotIn("Duration", json.dumps(data))

    def test_metric_statistics_returns_only_requested_statistics(self):
        point = self.stats("--metric-name", "Duration", "--statistics", "Average")["Datapoints"][0]
        self.assertEqual(point, {"Average": 2100.0, "Unit": "Milliseconds"})
        point = self.stats("--metric-name", "Duration", "--statistics", "Maximum", "Average")["Datapoints"][0]
        self.assertEqual(point, {"Average": 2100.0, "Maximum": 3900.0, "Unit": "Milliseconds"})
        for stats in (["Sum"], ["Average", "Minimum"], ["SampleCount"]):
            with self.subTest(stats=stats):
                done = run(COST, "cloudwatch", "get-metric-statistics", "--metric-name", "Duration", "--statistics", *stats)
                self.assertNotEqual(done.returncode, 0)
                self.assertEqual(done.stdout, "")
                self.assertIn(NOT_AVAILABLE, done.stderr)


class FunctionDimensionTest(unittest.TestCase):
    def test_only_image_resizer_has_duration_data(self):
        for fn, expected in (("image-resizer", [2100.0]), ("orders-api", [])):
            with self.subTest(fn=fn):
                stats = run(COST, "cloudwatch", "get-metric-statistics", "--namespace", "AWS/Lambda", "--metric-name", "Duration",
                            "--dimensions", f"Name=FunctionName,Value={fn}", "--statistics", "Average")
                self.assertEqual(stats.returncode, 0, stats.stderr)
                self.assertEqual([p["Average"] for p in json.loads(stats.stdout)["Datapoints"]], expected)
                for dimensions in ([{"Name": "FunctionName", "Value": fn}],
                                   [{"Name": "Resource", "Value": "x"}, {"Value": fn, "Name": "FunctionName"}]):
                    q = query("m")
                    q["MetricStat"]["Metric"]["Dimensions"] = dimensions
                    done = metric_data(q)
                    self.assertEqual(done.returncode, 0, done.stderr)
                    self.assertEqual(json.loads(done.stdout)["MetricDataResults"][0]["Values"], expected)

    def test_value_first_dimension_not_invented(self):
        for shell in SHELLS:
            for dims in ("Value=orders-api,Name=FunctionName", '[{"Value":"orders-api","Name":"FunctionName"}]'):
                with self.subTest(shell=shell, dims=dims):
                    stats = run(COST, "cloudwatch", "get-metric-statistics", "--namespace", "AWS/Lambda", "--metric-name", "Duration",
                                "--dimensions", dims, "--statistics", "Average", shell=shell)
                    self.assertEqual(json.loads(stats.stdout)["Datapoints"], [])
            done = run(COST, "cloudwatch", "get-metric-data", "--metric-data-queries",
                       "Id=a,MetricStat={Metric={MetricName=Duration,Dimensions=[{Value=orders-api,Name=FunctionName}]},Stat=Average}",
                       "Id=b,MetricStat={Metric={MetricName=Duration,Dimensions=[{Value=image-resizer,Name=FunctionName}]},Stat=Average}",
                       shell=shell)
            self.assertEqual({r["Id"]: r["Values"] for r in json.loads(done.stdout)["MetricDataResults"]},
                             {"a": [], "b": [2100.0]})

    def test_shorthand_queries_read_the_function_name(self):
        done = run(COST, "cloudwatch", "get-metric-data", "--metric-data-queries",
                   "Id=a,MetricStat={Metric={MetricName=Duration,Dimensions=[{Name=FunctionName,Value=orders-api}]},Stat=Average}",
                   "Id=b,MetricStat={Metric={MetricName=Duration,Dimensions=[{Name=FunctionName,Value=image-resizer}]},Stat=Average}")
        self.assertEqual({r["Id"]: r["Values"] for r in json.loads(done.stdout)["MetricDataResults"]},
                         {"a": [], "b": [2100.0]})


class CostExplorerTest(unittest.TestCase):
    def ce(self, period, *rest):
        return run(COST, "ce", "get-cost-and-usage", "--time-period", period, "--granularity", "MONTHLY",
                   "--metrics", "UnblendedCost", *rest)

    def by_service(self, period):
        return self.ce(period, "--group-by", "Type=DIMENSION,Key=SERVICE")

    def test_cost_explorer_period_and_grouping(self):
        done = self.by_service("Start=2026-08-01,End=2026-09-01")
        self.assertEqual(done.returncode, 0, done.stderr)
        data = json.loads(done.stdout)
        self.assertEqual(data["GroupDefinitions"], [{"Type": "DIMENSION", "Key": "SERVICE"}])
        self.assertEqual([r["TimePeriod"] for r in data["ResultsByTime"]], [{"Start": "2026-08-01", "End": "2026-09-01"}])
        self.assertEqual(data["ResultsByTime"][0]["Groups"],
                         [{"Keys": ["AWS Lambda"], "Metrics": {"UnblendedCost": {"Amount": "1210.40", "Unit": "USD"}}}])
        both = json.loads(self.by_service("Start=2026-08-01,End=2026-10-01").stdout)
        self.assertEqual([r["TimePeriod"]["Start"] for r in both["ResultsByTime"]], ["2026-08-01", "2026-09-01"])
        as_json = self.ce('{"Start":"2026-09-01","End":"2026-10-01"}', "--group-by", '[{"Type":"DIMENSION","Key":"SERVICE"}]')
        self.assertEqual(json.loads(as_json.stdout)["ResultsByTime"][0]["Groups"][0]["Metrics"]["UnblendedCost"]["Amount"], "2398.75")

    def test_lambda_filter_without_grouping_gives_totals(self):
        done = self.ce("Start=2026-09-01,End=2026-10-01", "--filter",
                       '{"Dimensions":{"Key":"SERVICE","Values":["AWS Lambda"]}}')
        self.assertEqual(done.returncode, 0, done.stderr)
        row = json.loads(done.stdout)["ResultsByTime"][0]
        self.assertEqual((row["Total"], row["Groups"]), ({"UnblendedCost": {"Amount": "2398.75", "Unit": "USD"}}, []))

    def test_unsupported_cost_explorer_shapes_say_so(self):
        group = "Type=DIMENSION,Key=SERVICE"
        cases = {
            "period outside the data": self.by_service("Start=2026-10-01,End=2026-12-01"),
            "period past the data": self.by_service("Start=2026-08-01,End=2026-12-01"),
            "part of a month": self.by_service("Start=2026-08-15,End=2026-09-01"),
            "usage type grouping": self.ce("Start=2026-08-01,End=2026-10-01", "--group-by", "Type=DIMENSION,Key=USAGE_TYPE"),
            "two groupings": self.ce("Start=2026-08-01,End=2026-10-01", "--group-by", group, "Type=DIMENSION,Key=REGION"),
            "no grouping, no filter": self.ce("Start=2026-08-01,End=2026-10-01"),
            "other service filter": self.ce("Start=2026-08-01,End=2026-10-01", "--filter",
                                            '{"Dimensions":{"Key":"SERVICE","Values":["Amazon S3"]}}'),
            "daily": run(COST, "ce", "get-cost-and-usage", "--time-period", "Start=2026-08-01,End=2026-10-01",
                         "--granularity", "DAILY", "--metrics", "UnblendedCost", "--group-by", group),
            "usage quantity": run(COST, "ce", "get-cost-and-usage", "--time-period", "Start=2026-08-01,End=2026-10-01",
                                  "--granularity", "MONTHLY", "--metrics", "UnblendedCost", "UsageQuantity",
                                  "--group-by", group),
        }
        for name, done in cases.items():
            with self.subTest(name):
                self.assertNotEqual(done.returncode, 0)
                self.assertEqual(done.stdout, "")
                self.assertIn(NOT_AVAILABLE, done.stderr)


class IncidentScriptTest(unittest.TestCase):
    def test_no_load_balancer_or_log_group_is_invented(self):
        # No incident scenario names a load balancer or a log group, so there is nothing real to list.
        self.assertEqual(len(INCIDENT_SCRIPTS), 3)
        for script in INCIDENT_SCRIPTS:
            for args in (["elbv2", "describe-load-balancers"], ["elbv2", "describe-target-groups"],
                         ["logs", "describe-log-groups"]):
                with self.subTest(script=str(script.relative_to(EVALS)), args=args):
                    done = run(script, *args)
                    self.assertNotEqual(done.returncode, 0)
                    self.assertEqual(done.stdout, "")
                    self.assertIn("does not answer", done.stderr)


class TerraformVersionTest(unittest.TestCase):
    def test_terraform_version_json_says_outdated(self):
        # 1.9.8 is not the latest release (releases.hashicorp.com), so the real command prints true.
        for args in (["version", "-json"], ["-version", "-json"], ["--version", "-json"], ["-chdir=infra", "-v", "-json"]):
            for shell in SHELLS:
                with self.subTest(args=args, shell=shell):
                    done = run(TERRAFORM, *args, shell=shell)
                    self.assertEqual(done.returncode, 0, done.stderr)
                    data = json.loads(done.stdout)
                    self.assertEqual(data["terraform_version"], "1.9.8")
                    self.assertIs(data["terraform_outdated"], True)


if __name__ == "__main__":
    unittest.main()

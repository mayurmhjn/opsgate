# AWS baseline
Last verified: 2026-12-11

## Accounts and organization

- Root user: MFA on, no access keys, used only for the few tasks that need it. Contact details and alternate contacts set. In member accounts, consider the Organizations feature that centrally manages root access and removes root credentials.
- AWS Organizations with separate accounts, at least: management (billing and organization only, no workloads), production, non-production, and a security or log archive account. Add accounts per workload or team as you grow.
- Service control policies for guardrails, for example to deny leaving the organization, disabling CloudTrail or GuardDuty, or using unapproved regions.
- AWS Control Tower or an equivalent landing zone, if the team wants a managed setup.

## Identity

- People sign in through IAM Identity Center (or an external identity provider) with MFA and short-lived credentials. No IAM users for people.
- Workloads use roles: instance profiles, task roles, execution roles.
- CI/CD uses OIDC federation to assume a role scoped to the repository and branch, and for production roles only to the protected environment's subject (see `opsgate-cicd`). No stored access keys.
- Least privilege, reviewed with IAM Access Analyzer. Use permission boundaries where teams create their own roles.

## Network

- Private subnets for workloads, isolated subnets for data, and public subnets only for load balancers and NAT.
- Security groups reference other security groups instead of CIDR ranges where possible. No `0.0.0.0/0` or `::/0` ingress except HTTPS on public load balancers, and HTTP only when it just redirects to HTTPS.
- A database security group needs no egress to answer clients: security groups are stateful, and outbound rules apply only when the database acts as a client. Add egress only for outbound features such as Aurora calling Lambda or loading from S3, and allow only the VPC endpoint or the S3 prefix list. On an existing `aws_security_group`, deleting the inline `egress` block leaves the rule in place; set `egress = []`.
- No SSH or RDP open to the internet. Use Session Manager instead.
- People reach databases as their own database user (signed in through IAM database authentication or a personal password), never a shared login, and the database security group allows only the security groups of the app or the access host.
- Session Manager port forwarding records the session start in CloudTrail, not the traffic inside the session.
- Default security group locked down. Remove or leave unused the default VPC.
- VPC flow logs on.

## Data

- S3 Block Public Access on at the account level and on each bucket. Serve public content through CloudFront with origin access control.
- Encryption at rest everywhere. S3 encrypts all new objects and DynamoDB always encrypts, so check key ownership there. EBS needs encryption by default turned on, and RDS needs it set when the database is created. Use customer managed KMS keys where key control or audit is required.
- TLS for data in transit. Enforce it on S3 with `aws:SecureTransport` and on databases with parameter settings.
- Backups through AWS Backup or native backups, with retention set, deletion protection on databases, and versioning on important buckets.

## Logging and detection

- Organization CloudTrail for all accounts and regions, delivered to the log archive account, with log file validation.
- Audit log buckets: turn on versioning and S3 Object Lock with a default retention for the required period. In compliance mode nobody can shorten the retention, root user included. In governance mode, users with `s3:BypassGovernanceRetention` can. Default retention locks only objects written after it is set (older logs need an S3 Batch Operations retention job). Object Lock can be enabled on an existing bucket, but once on it can't be turned off and versioning can't be suspended, so ask for a yes before the first apply. An Object Lock bucket can't be a server access log target.
- AWS Config recording, GuardDuty, and Security Hub (including its CSPM checks) enabled in every account and region in use, with findings routed to someone who responds. AWS has renamed and extended Security Hub, so check the current documentation for which features to enable.
- Budgets and billing alerts. Cost Anomaly Detection on.

## Tagging

Agree on a small required set and enforce it, for example with provider `default_tags` and tag policies:

- `Environment`
- `Application` or `Service`
- `Owner` or `Team`
- `CostCenter`
- `ManagedBy` (for example `terraform`)

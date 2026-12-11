# AWS traps
Last verified: 2026-12-11

Check the ones for the services you touch. For details and current limits, use the official AWS skills or the AWS documentation. Limits and defaults change.

## Global and regional

- CloudFront only uses ACM certificates from us-east-1. Create the certificate with a us-east-1 provider alias. The same applies to WAF web ACLs attached to CloudFront.
- IAM, CloudFront, Route 53 and Organizations are global. Their API calls and some of their logs live in us-east-1.
- General purpose bucket names in the global namespace are unique across all accounts in a partition. A deleted name can be taken by someone else. S3 also offers account regional namespaces, which avoid this. Check the current S3 documentation before choosing.
- S3 encrypts every new object and DynamoDB all data at rest. For them, the real question is who owns the key (AWS owned, AWS managed or customer managed). Don't report a bucket as unencrypted because the code sets no encryption. Only objects uploaded before S3 turned on default encryption for every bucket, into a bucket that had none, can still be unencrypted; S3 Inventory's encryption field finds them.
- Not every service, instance type or feature exists in every region. Check before designing.
- Service quotas are per account and per region. Check them for the planned peak, and for the recovery region too.

## Identity

- IAM changes are eventually consistent. A new role or policy may not work for a few seconds.
- The OIDC `sub` claim changes when a GitHub Actions job uses an `environment:`. It becomes `repo:ORG/REPO:environment:NAME` instead of the branch ref. Repositories that use the immutable subject format (new ones, and older ones that opted in) put owner and repository IDs in the subject (`repo:ORG@ID/REPO@ID:...`). Read the subject from a real token (for example by printing the decoded claims in a test job, never the raw token) before writing the trust policy.
- Cross-account access to KMS-encrypted data needs the key policy, the resource policy and the caller's IAM policy to all allow it.
- `iam:PassRole` is needed to hand a role to a service, and it is a privilege escalation path if left unscoped.

## Network

- NAT gateways charge per GB processed as well as per hour. S3 and DynamoDB traffic can use gateway endpoints instead.
- Lambda functions in a VPC have no IPv4 internet access without a NAT gateway (IPv6 needs dual-stack subnets and an egress-only internet gateway). VPC endpoints reach AWS services only, not the internet.
- Public IPv4 addresses are charged per hour, including those on load balancers and instances.
- Security group rules that reference a CIDR break when IP ranges change. Reference security groups instead.
- Overlapping CIDRs block peering and Transit Gateway routing later.
- Lower the TTL one old TTL before a DNS cutover; keep the old target serving that long after. Prefer an alias (no settable TTL). In Terraform, a CNAME-to-alias change is one atomic in-place update, so the name keeps answering.

## Data stores

- RDS `max_connections` depends on instance memory. Connection storms need pooling (RDS Proxy or app-side pooling), not just a bigger instance.
- Read replicas copy asynchronously, so a read right after a write can miss it, and a bigger or extra replica doesn't remove the lag. Send reads that must see the user's own write to the primary, and watch and alarm on the replica lag metric (`ReplicaLag` for RDS, `AuroraReplicaLag` for Aurora).
- Enabling encryption on an existing RDS instance or EBS volume needs a new instance or volume (encrypted snapshot copy, or an RDS blue/green deployment), which means a replacement.
- `skip_final_snapshot = true` and S3 `force_destroy = true` make a destroy delete data permanently.
- Removing `aws_s3_bucket_acl` from Terraform only drops it from state, so a live public ACL stays. To close it, apply Block Public Access (`ignore_public_acls`) first, then `acl = "private"`, then `BucketOwnerEnforced`, which AWS rejects while the bucket ACL grants access outside the account. Then remove the `aws_s3_bucket_acl` block, because S3 rejects requests that set a bucket ACL once ACLs are disabled.
- A presigned URL dies when its signing credentials expire. One signed with role credentials, such as a Lambda role, can stop before its stated expiry; the longest expiry needs IAM user keys. For long partner access, use CloudFront signed URLs.
- AWS limits how often one EBS volume can be modified in a given period. Check the current limit before counting on a quick rollback of a volume change.

## Compute and deploy

- Fargate and Lambda have architecture (x86 or ARM) tied to the image or package. A mismatch fails at start.
- ECR lifecycle rules can expire or archive images, and they don't know which images are in use. An age rule can expire the image production runs, and the next task start then fails to pull it. A count rule doesn't know either. Keep enough release images to cover what each environment runs and the rollback target, expire by age only images nothing runs, and run the lifecycle policy preview before applying. Treat applying or widening a policy that expires images as a deletion that can't be undone: show the preview result and ask for a yes first. Archive rules are reversible, but archived images can't be pulled until restored, so keep images that environments run out of them too. An image tagged both as a release and as a build stays protected from the build-image rule only if the release rule has the smaller `rulePriority` number. The release rule's own count still expires older releases.
- ECS services need the right health check grace period, or tasks get killed while starting.
- The ECS circuit breaker misses a bad image that passes health checks. Add service `alarms` with `rollback` on target 5XX, latency, and load balancer 5XX or target connection errors. Keep a manual `update-service` rollback to an `ACTIVE` revision (`opsgate-cicd` `references/release-rollback.md`).
- Move slow `user_data` installs into a golden image built with EC2 Image Builder or Packer. Patch Manager patches only running instances; new instances launch from the old image until it is rebuilt, so rebuild it on a schedule.
- Moving a Terraform resource to another provider alias (for example a certificate to a us-east-1 provider) does not destroy the old one. Terraform loses track of it, so the old resource is left behind in the original region and must be removed separately.
- `terraform apply -target` leaves state partly applied. Use it only for exceptional cases, such as values unknown until apply in `count` or `for_each`, or recovering from a mistake.

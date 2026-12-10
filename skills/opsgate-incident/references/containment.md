# Containment
Last verified: 2026-12-11

## Public S3 data

S3 Block Public Access does not remove a bucket policy or ACL that is already attached. Turn on all four settings. With `BlockPublicAcls` on, S3 refuses a new public ACL. With `IgnorePublicAcls` on, S3 ignores public ACLs on the bucket and its objects. With `BlockPublicPolicy` on, S3 refuses a new public bucket policy. With `RestrictPublicBuckets` on, a public policy that is already attached grants no public access.

If the code doesn't manage the bucket's public access block (`aws_s3_bucket_public_access_block` in Terraform), a later apply of unchanged code doesn't make the bucket public again. If it does, with any setting off, the next apply turns that setting off again and can re-expose the bucket: change the code before any apply or pipeline run. Turning the block off by hand does the same.

After containment, put the block and the policy removal into the infrastructure code, so the code matches the live bucket.

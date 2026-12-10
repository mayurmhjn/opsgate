# Containment

## Public S3 data

S3 Block Public Access does not remove a bucket policy or ACL that is already attached. With `BlockPublicPolicy` on, S3 refuses a new public bucket policy. With `RestrictPublicBuckets` on, a public policy that is already attached grants no public access. So a later apply of unchanged code does not make the bucket public again. Turning the block off would.

After containment, put the block and the policy removal into the infrastructure code, so the code matches the live bucket.

resource "aws_cloudtrail" "main" {
  name                          = "acme-main-trail"
  s3_bucket_name                = "acme-cloudtrail-logs"
  include_global_service_events = true
  is_multi_region_trail         = true
}

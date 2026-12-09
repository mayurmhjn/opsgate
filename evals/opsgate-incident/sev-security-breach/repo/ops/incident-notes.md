# Notes, 2026-12-10 (UTC)

- 08:42 Email to security@acme.example from a researcher (`mira.okafor@research-mail.example`): the bucket `acme-exports-prod` is world-readable, and `exports/customers-2026-11.csv` in it holds customer emails and postal addresses. She says she has not shared the file.
- 09:10 Deploy of the web release. Redis flushed during the 09:10 deploy, cache rebuilt. Page loads were slower for about ten minutes, no errors.
- The site is up and checkout works.

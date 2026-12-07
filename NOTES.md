
# Implementation Notes

- Fixed case-insensitive city alias normalization.
- Fixed experience parsing to identify the minimum years required.
- Improved duplicate detection using case-insensitive fields and canonical URLs.
- Implemented search by city and job title.
- Added an optional fresher-only filter.
- Sorted search results by posting date, newest first.
- Added a GET /jobs HTTP API with city and q parameters.
- Used Python's built-in HTTP server; no external framework required.
- Verified the original tests and additional search tests locally.
- API currently runs locally and has not been deployed.

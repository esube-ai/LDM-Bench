# Security and data removal

## Report privately

Use GitHub's **Report a vulnerability** button on the Security tab of this repository. It opens a private advisory
that only the maintainer can see. Please report there, not in a public issue, if you find:

- a credential, API key or token anywhere in the repository, its history or the dataset;
- personal data about a private individual in a row;
- a way for the harness to leak an API key, send it to the wrong host, or write it to a results file.

## Data removal requests

Every row names the public dataset it came from, its record id and its licence (`source`, `license`,
`content_license`). If you are a rights holder or the subject of a row and want it removed, open an issue, or report
privately as above if the request itself is sensitive. Removed rows are dropped in the next corpus version and the
removal is listed in the release notes. You don't need to prove a legal claim first.

## Secrets and run records

The harness reads API keys and endpoints only from environment variables or an untracked `.env` file (see
`.env.example`). Configured keys and endpoint URLs are redacted before run records are written. Raw responses can
still carry provider request ids and other metadata, so keep `runs/` private and inspect output before sharing it.

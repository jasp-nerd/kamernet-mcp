# Security Policy

## Supported versions

Only the latest release on PyPI is supported with security fixes.

## Reporting a vulnerability

Please **do not** open a public issue for security problems. Instead, use
[GitHub's private vulnerability reporting](https://github.com/jasp-nerd/kamernet-mcp/security/advisories/new)
on this repository. You'll get a response within a week.

## Scope notes

- This server handles Kamernet credentials only when the user opts in via
  `KAMERNET_EMAIL`/`KAMERNET_PASSWORD`. Credentials are read from the
  environment, never logged, and never written to disk. Browser session
  cookies are cached in the OS user-data directory.
- Anything that could leak credentials or cookies, bypass the reply cap, or
  make the server exceed its politeness guarantees is in scope.

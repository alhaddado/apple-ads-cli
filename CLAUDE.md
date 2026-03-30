# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project overview

CLI tool wrapping the Apple Search Ads Campaign Management API v5. Built with Click, outputs JSON to stdout, designed to be agent-friendly (pipeable, no interactive prompts outside `auth init`).

## Development commands

```bash
# Install in editable mode (from project root, with venv active)
pip install -e .

# Run the CLI
apple-ads --help
apple-ads campaigns list
apple-ads auth status

# Activate the virtual environment
source .venv/bin/activate
```

No tests, linter, or formatter are configured yet.

## Architecture

Three-layer design, all in `apple_ads_cli/`:

- **`cli.py`** -- Click command groups (`main` -> `auth`, `campaigns`, `adgroups`, `keywords`, `negative-keywords`, `ads`, `creatives`, `apps`, `geo`, `reports`, `acl`). All commands output JSON via the `output()` helper. Mutation commands accept JSON via `--data` flag or stdin pipe.
- **`client.py`** -- `AppleAdsClient` class. Thin wrapper over `requests.Session` with retry logic (exponential backoff for 429/network errors), automatic 401 token refresh, and org-scoped headers (`X-AP-Context`). Every method maps 1:1 to an API v5 endpoint.
- **`auth.py`** -- OAuth2 client credentials flow. Generates ES256 JWT client secrets from a PEM private key, exchanges them for access tokens, caches tokens to `~/.apple-ads/token.json`. Credentials resolve from env vars (`APPLE_ADS_*`) first, then `~/.apple-ads/config.json`.

## Key conventions

- All CLI output is JSON (via `output()` in `cli.py`). Never print plain text except through `output()`.
- `find` subcommands use POST with a selector body; `list` subcommands use GET with pagination params.
- Bulk operations (keywords, negative keywords) accept JSON arrays, not single objects.
- The client auto-refreshes tokens on 401 and retries with backoff on 429, so callers don't handle auth errors.
- Credential lookup order: `APPLE_ADS_{NAME}` env var -> `~/.apple-ads/config.json` field.

## Adding a new API endpoint

1. Add the method to `AppleAdsClient` in `client.py` following the existing pattern (`self._request(METHOD, path, ...)`).
2. Add the Click command in `cli.py` under the appropriate group, using `make_client()` and `output()`.
3. For mutations, use `read_json_input(data)` to support both `--data` and stdin.

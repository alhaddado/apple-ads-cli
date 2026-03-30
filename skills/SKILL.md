---
name: apple-ads-cli
description: Use when the user wants to interact with Apple Ads (Apple Search Ads) API - managing campaigns, ad groups, keywords, reports, creatives, budget orders, or any Apple Ads operations. Triggers on apple ads, search ads, campaign management, ad groups, targeting keywords, apple ads api.
---

# Apple Ads CLI

## Overview

A Python CLI that wraps the Apple Ads Campaign Management API v5. All output is JSON. Designed for agent use.

## Running the CLI

The CLI must be installed first (`pip install -e .` from the project root). Then run commands with:

```bash
apple-ads <group> <command> [args] [options]
```

If installed in a venv, activate it first or call the binary directly from the venv's `bin/` directory.

## Authentication

Credentials are stored at `~/.apple-ads/config.json` (or via env vars prefixed `APPLE_ADS_`). Access tokens are cached at `~/.apple-ads/token.json` and auto-refresh on expiry.

### Env vars (take precedence over config file)

- `APPLE_ADS_CLIENT_ID`
- `APPLE_ADS_TEAM_ID`
- `APPLE_ADS_KEY_ID`
- `APPLE_ADS_PRIVATE_KEY_PATH`
- `APPLE_ADS_ORG_ID`

### Setup commands

```bash
# Generate EC P-256 keypair (upload public-key.pem to Apple Ads UI > Account Settings > API)
apple-ads auth keygen

# Store credentials (client_id, team_id, key_id come from Apple Ads UI after uploading public key)
apple-ads auth init

# Check what's configured
apple-ads auth status

# Get/refresh access token
apple-ads auth token
apple-ads auth token --refresh
```

## Command Reference

All commands that accept data support `--data '{"json": "here"}'` or piping JSON via stdin.

### Campaigns

```bash
apple-ads campaigns list [--limit N] [--offset N]
apple-ads campaigns get <campaign_id>
apple-ads campaigns find --data '<selector_json>'
apple-ads campaigns create --data '<campaign_json>'
apple-ads campaigns update <campaign_id> --data '<update_json>'
apple-ads campaigns delete <campaign_id>
```

Example create payload:
```json
{
  "orgId": 40669820,
  "adChannelType": "SEARCH",
  "supplySources": ["APPSTORE_SEARCH_RESULTS"],
  "billingEvent": "TAPS",
  "name": "My Campaign",
  "budgetAmount": {"amount": "2000", "currency": "USD"},
  "dailyBudgetAmount": {"amount": "300", "currency": "USD"},
  "adamId": 427916203,
  "countriesOrRegions": ["US"]
}
```

Example update (partial updates supported, wrap in `campaign` envelope):
```json
{"campaign": {"name": "New Name", "countriesOrRegions": ["US", "CA"]}}
```

### Ad Groups

```bash
apple-ads adgroups list <campaign_id> [--limit N] [--offset N]
apple-ads adgroups get <campaign_id> <adgroup_id>
apple-ads adgroups find <campaign_id> --data '<selector_json>'
apple-ads adgroups find-org --data '<selector_json>'
apple-ads adgroups create <campaign_id> --data '<adgroup_json>'
apple-ads adgroups update <campaign_id> <adgroup_id> --data '<update_json>'
apple-ads adgroups delete <campaign_id> <adgroup_id>
```

### Targeting Keywords

```bash
apple-ads keywords list <campaign_id> <adgroup_id> [--limit N] [--offset N]
apple-ads keywords get <campaign_id> <adgroup_id> <keyword_id>
apple-ads keywords find <campaign_id> --data '<selector_json>'
apple-ads keywords create <campaign_id> <adgroup_id> --data '[<keywords_array>]'
apple-ads keywords update <campaign_id> <adgroup_id> --data '[<keywords_array>]'
apple-ads keywords delete <campaign_id> <adgroup_id> <keyword_id>
apple-ads keywords delete-bulk <campaign_id> <adgroup_id> --data '[id1, id2]'
```

### Negative Keywords

Campaign-level and ad group-level. Replace `<scope>` with `campaign` or `adgroup`.

```bash
# Campaign-level
apple-ads negative-keywords list-campaign <campaign_id>
apple-ads negative-keywords get-campaign <campaign_id> <keyword_id>
apple-ads negative-keywords find-campaign <campaign_id> --data '<selector>'
apple-ads negative-keywords create-campaign <campaign_id> --data '[<keywords>]'
apple-ads negative-keywords update-campaign <campaign_id> --data '[<keywords>]'
apple-ads negative-keywords delete-campaign <campaign_id> --data '[id1, id2]'

# Ad group-level
apple-ads negative-keywords list-adgroup <campaign_id> <adgroup_id>
apple-ads negative-keywords get-adgroup <campaign_id> <adgroup_id> <keyword_id>
apple-ads negative-keywords find-adgroup <campaign_id> <adgroup_id> --data '<selector>'
apple-ads negative-keywords create-adgroup <campaign_id> <adgroup_id> --data '[<keywords>]'
apple-ads negative-keywords update-adgroup <campaign_id> <adgroup_id> --data '[<keywords>]'
apple-ads negative-keywords delete-adgroup <campaign_id> <adgroup_id> --data '[id1, id2]'
```

### Ads

```bash
apple-ads ads list <campaign_id> <adgroup_id>
apple-ads ads get <campaign_id> <adgroup_id> <ad_id>
apple-ads ads find <campaign_id> --data '<selector>'
apple-ads ads find-org --data '<selector>'
apple-ads ads create <campaign_id> <adgroup_id> --data '<ad_json>'
apple-ads ads update <campaign_id> <adgroup_id> <ad_id> --data '<update_json>'
apple-ads ads delete <campaign_id> <adgroup_id> <ad_id>
```

### Creatives

```bash
apple-ads creatives list
apple-ads creatives get <creative_id>
apple-ads creatives find --data '<selector>'
apple-ads creatives create --data '<creative_json>'
```

### Budget Orders

```bash
apple-ads budget-orders list [--limit N] [--offset N]
apple-ads budget-orders get <budget_order_id>
apple-ads budget-orders create --data '<budget_order_json>'
apple-ads budget-orders update <budget_order_id> --data '<update_json>'
```

### Apps

```bash
apple-ads apps search "query string"
apple-ads apps search "query string" --own    # only your apps
apple-ads apps get <adam_id>
apple-ads apps eligibility <adam_id>
```

### Geolocations

```bash
apple-ads geo search "United States" --entity Country
apple-ads geo search "California" --entity AdminArea
apple-ads geo search "San Francisco" --entity Locality --limit 50
apple-ads geo get <geo_id>
```

### Reports

All report commands require a ReportingRequest JSON payload with `startTime`, `endTime`, and optional `selector`, `groupBy`, `timeZone`, `granularity`.

```bash
apple-ads reports campaigns --data '<report_request>'
apple-ads reports adgroups <campaign_id> --data '<report_request>'
apple-ads reports keywords <campaign_id> --data '<report_request>'
apple-ads reports keywords <campaign_id> --adgroup-id <id> --data '<report_request>'
apple-ads reports searchterms <campaign_id> --data '<report_request>'
apple-ads reports searchterms <campaign_id> --adgroup-id <id> --data '<report_request>'
apple-ads reports ads <campaign_id> --data '<report_request>'
```

Example report request:
```json
{
  "startTime": "2024-01-01",
  "endTime": "2024-01-31",
  "granularity": "DAILY",
  "selector": {
    "orderBy": [{"field": "impressions", "sortOrder": "DESCENDING"}],
    "pagination": {"offset": 0, "limit": 100}
  }
}
```

### Impression Share Reports

```bash
apple-ads reports impression-share --data '<report_request>'
apple-ads reports impression-share-get <report_id>
apple-ads reports impression-share-list
```

### ACL / User Info

```bash
apple-ads acl list    # get orgs and roles
apple-ads acl me      # get current caller details
```

## Selector Format

Find endpoints accept a selector for filtering:

```json
{
  "conditions": [
    {"field": "status", "operator": "EQUALS", "values": ["ENABLED"]},
    {"field": "name", "operator": "CONTAINS", "values": ["brand"]}
  ],
  "orderBy": [{"field": "name", "sortOrder": "ASCENDING"}],
  "pagination": {"offset": 0, "limit": 50},
  "fields": ["id", "name", "status"]
}
```

Operators: `EQUALS`, `NOT_EQUALS`, `GREATER_THAN`, `LESS_THAN`, `IN`, `CONTAINS`, `STARTSWITH`, `ENDSWITH`, `CONTAINS_ANY`, `CONTAINS_ALL`, `IS`, `BETWEEN`.

## Response Format

All responses follow this structure:

```json
{
  "data": { ... },
  "pagination": {"totalResults": 10, "startIndex": 0, "itemsPerPage": 20},
  "error": null
}
```

## API Details

- Base URL: `https://api.searchads.apple.com/api/v5/`
- Auth: OAuth2 with ES256 JWT client secret
- Token endpoint: `https://appleid.apple.com/auth/oauth2/token`
- Token TTL: 3600 seconds (auto-refreshed)
- Rate limits: exponential backoff built in (2s, 4s, 8s, 16s)
- Max client secret lifetime: 180 days

## Source Code

- `apple_ads_cli/auth.py` - JWT generation, token management, credential storage
- `apple_ads_cli/client.py` - API client with all endpoint methods
- `apple_ads_cli/cli.py` - Click CLI commands

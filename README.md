# apple-ads-cli

A Python CLI wrapping the [Apple Search Ads Campaign Management API v5](https://developer.apple.com/documentation/apple_search_ads). All output is JSON. Designed to be used by AI agents (Claude Code, etc.) to manage Apple Ads campaigns programmatically.

## Why this exists

The Apple Search Ads API requires OAuth2 with ES256 JWT client secrets, org-scoped headers, and nested resource paths. This CLI handles all of that so an AI agent can manage campaigns, keywords, reports, and more with simple shell commands and JSON payloads -- no SDK integration needed.

## Installation

Requires Python 3.10+.

```bash
git clone <repo-url> && cd apple-ads-cli
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

Verify:

```bash
apple-ads --version
apple-ads --help
```

## Authentication setup

### 1. Generate a keypair

```bash
apple-ads auth keygen --output-dir .
```

This creates `private-key.pem` and `public-key.pem`. Upload the **public key** to the Apple Ads UI under Account Settings > API.

### 2. Store credentials

After uploading the public key, Apple provides `clientId`, `teamId`, and `keyId`. Run:

```bash
apple-ads auth init
```

This prompts for each value and your `orgId`, then saves them to `~/.apple-ads/config.json`.

Alternatively, set environment variables (these take precedence over the config file):

```bash
export APPLE_ADS_CLIENT_ID="..."
export APPLE_ADS_TEAM_ID="..."
export APPLE_ADS_KEY_ID="..."
export APPLE_ADS_PRIVATE_KEY_PATH="/path/to/private-key.pem"
export APPLE_ADS_ORG_ID="..."
```

### 3. Verify

```bash
apple-ads auth status    # show configured credentials
apple-ads auth token     # get an access token (cached for 1 hour)
apple-ads acl me         # confirm API access works
```

## Usage

Every command outputs JSON to stdout. Commands that create or update resources accept JSON via `--data '<json>'` or piped from stdin.

### Campaigns

```bash
apple-ads campaigns list [--limit N] [--offset N]
apple-ads campaigns get <campaign_id>
apple-ads campaigns find --data '<selector_json>'
apple-ads campaigns create --data '<campaign_json>'
apple-ads campaigns update <campaign_id> --data '<update_json>'
apple-ads campaigns delete <campaign_id>
```

Create example:

```bash
apple-ads campaigns create --data '{
  "orgId": 40669820,
  "adChannelType": "SEARCH",
  "supplySources": ["APPSTORE_SEARCH_RESULTS"],
  "billingEvent": "TAPS",
  "name": "My Campaign",
  "budgetAmount": {"amount": "2000", "currency": "USD"},
  "dailyBudgetAmount": {"amount": "300", "currency": "USD"},
  "adamId": 427916203,
  "countriesOrRegions": ["US"]
}'
```

Update example (partial updates supported, wrap in `campaign` envelope):

```bash
apple-ads campaigns update 12345 --data '{"campaign": {"name": "New Name"}}'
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

Bulk operations -- `create` and `update` accept JSON arrays, not single objects.

```bash
apple-ads keywords list <campaign_id> <adgroup_id> [--limit N] [--offset N]
apple-ads keywords get <campaign_id> <adgroup_id> <keyword_id>
apple-ads keywords find <campaign_id> --data '<selector_json>'
apple-ads keywords create <campaign_id> <adgroup_id> --data '[{"text": "my keyword", "matchType": "BROAD"}]'
apple-ads keywords update <campaign_id> <adgroup_id> --data '[<keywords_array>]'
apple-ads keywords delete <campaign_id> <adgroup_id> <keyword_id>
apple-ads keywords delete-bulk <campaign_id> <adgroup_id> --data '[id1, id2]'
```

### Negative Keywords

Available at both campaign and ad group level:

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

All report commands require a JSON payload with `startTime`, `endTime`, and optionally `selector`, `groupBy`, `timeZone`, `granularity`.

```bash
apple-ads reports campaigns --data '<report_request>'
apple-ads reports adgroups <campaign_id> --data '<report_request>'
apple-ads reports keywords <campaign_id> --data '<report_request>'
apple-ads reports keywords <campaign_id> --adgroup-id <id> --data '<report_request>'
apple-ads reports searchterms <campaign_id> --data '<report_request>'
apple-ads reports searchterms <campaign_id> --adgroup-id <id> --data '<report_request>'
apple-ads reports ads <campaign_id> --data '<report_request>'
```

Report request example:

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

## Selector format

`find` commands accept a selector body for filtering and sorting:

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

Supported operators: `EQUALS`, `NOT_EQUALS`, `GREATER_THAN`, `LESS_THAN`, `IN`, `CONTAINS`, `STARTSWITH`, `ENDSWITH`, `CONTAINS_ANY`, `CONTAINS_ALL`, `IS`, `BETWEEN`.

## Response format

All API responses follow this structure:

```json
{
  "data": { ... },
  "pagination": {"totalResults": 10, "startIndex": 0, "itemsPerPage": 20},
  "error": null
}
```

## Piping and agent usage

The CLI is designed for composability. All output is JSON, and mutation commands read JSON from stdin:

```bash
# Pipe a report request from a file
cat report_request.json | apple-ads reports campaigns --data -

# Chain with jq
apple-ads campaigns list | jq '.data[] | {id, name, status}'

# Use in scripts
CAMPAIGN_ID=$(apple-ads campaigns list | jq -r '.data[0].id')
apple-ads adgroups list "$CAMPAIGN_ID"
```

## Claude Code skill

This project includes a Claude Code skill that teaches Claude how to use the CLI. When installed, Claude can manage your Apple Ads campaigns directly through conversation.

### Installing the skill

Copy the skill file to your Claude Code skills directory:

```bash
mkdir -p ~/.claude/skills/apple-ads-cli
cp skills/SKILL.md ~/.claude/skills/apple-ads-cli/SKILL.md
```

Or create it manually at `~/.claude/skills/apple-ads-cli/SKILL.md` with the following frontmatter and content:

```yaml
---
name: apple-ads-cli
description: Use when the user wants to interact with Apple Ads (Apple Search Ads) API - managing campaigns, ad groups, keywords, reports, creatives, budget orders, or any Apple Ads operations. Triggers on apple ads, search ads, campaign management, ad groups, targeting keywords, apple ads api.
---
```

The body should contain the full command reference, authentication details, selector format, and example payloads. See `skills/SKILL.md` in this repo for the complete file.

### What the skill enables

Once installed, you can ask Claude Code things like:

- "List my Apple Ads campaigns"
- "Create a new campaign targeting the US for app 427916203"
- "Show me keyword performance for campaign 12345 last month"
- "Pause ad group 67890 in campaign 12345"
- "Add negative keywords to my brand campaign"
- "Pull a daily impressions report for January"

Claude will use the CLI to execute the commands and return the results.

### Updating the skill

If you add new commands to the CLI, update the skill file at `~/.claude/skills/apple-ads-cli/SKILL.md` to include the new commands so Claude knows about them.

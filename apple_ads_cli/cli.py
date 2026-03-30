"""Apple Ads CLI - Agent-friendly command-line interface for Apple Ads API v5."""

import json
import sys

import click

from .auth import (
    generate_keypair,
    get_access_token,
    load_config,
    resolve_credentials,
    save_config,
)
from .client import AppleAdsClient


def output(data: dict | list | str) -> None:
    """Print JSON output to stdout."""
    if isinstance(data, str):
        click.echo(json.dumps({"message": data}))
    else:
        click.echo(json.dumps(data, indent=2, default=str))


def read_json_input(data: str | None) -> dict | list:
    """Read JSON from --data flag or stdin."""
    if data == "-" or (data is None and not sys.stdin.isatty()):
        raw = sys.stdin.read()
    elif data is not None:
        raw = data
    else:
        raise click.UsageError("Provide JSON via --data or pipe to stdin")
    try:
        return json.loads(raw)
    except json.JSONDecodeError as e:
        raise click.UsageError(f"Invalid JSON: {e}") from e


def make_client() -> AppleAdsClient:
    return AppleAdsClient()


# ── Root ──


@click.group()
@click.version_option(version="0.1.0")
def main():
    """Apple Ads Campaign Management API v5 CLI.

    Configure credentials via env vars (APPLE_ADS_CLIENT_ID, APPLE_ADS_TEAM_ID,
    APPLE_ADS_KEY_ID, APPLE_ADS_PRIVATE_KEY_PATH, APPLE_ADS_ORG_ID) or run
    `apple-ads auth init`.
    """


# ── Auth ──


@main.group()
def auth():
    """Authentication and credential management."""


@auth.command("init")
@click.option("--client-id", prompt="Client ID", help="Your clientId from Apple Ads")
@click.option("--team-id", prompt="Team ID", help="Your teamId from Apple Ads")
@click.option("--key-id", prompt="Key ID", help="Your keyId from Apple Ads")
@click.option("--private-key-path", prompt="Private key path", help="Path to private-key.pem")
@click.option("--org-id", prompt="Organization ID", help="Your orgId for API calls")
def auth_init(client_id: str, team_id: str, key_id: str, private_key_path: str, org_id: str):
    """Set up API credentials (stored in ~/.apple-ads/config.json)."""
    config = load_config()
    config.update({
        "client_id": client_id,
        "team_id": team_id,
        "key_id": key_id,
        "private_key_path": private_key_path,
        "org_id": org_id,
    })
    save_config(config)
    output("Credentials saved to ~/.apple-ads/config.json")


@auth.command("token")
@click.option("--refresh", is_flag=True, help="Force refresh the token")
def auth_token(refresh: bool):
    """Get an access token (cached unless --refresh)."""
    token = get_access_token(force_refresh=refresh)
    output({"access_token": token})


@auth.command("keygen")
@click.option("--output-dir", default=".", help="Directory to write key files")
def auth_keygen(output_dir: str):
    """Generate an EC P-256 keypair for Apple Ads API authentication."""
    priv, pub = generate_keypair(output_dir)
    output({"private_key": priv, "public_key": pub, "message": "Upload the public key to Apple Ads UI"})


@auth.command("status")
def auth_status():
    """Show current credential configuration."""
    creds = resolve_credentials()
    status = {}
    for key, val in creds.items():
        if val and "key" in key.lower() and "path" not in key.lower():
            status[key] = val[:8] + "..."
        elif val:
            status[key] = val
        else:
            status[key] = None
    output(status)


# ── Campaigns ──


@main.group()
def campaigns():
    """Manage campaigns."""


@campaigns.command("list")
@click.option("--limit", default=20, help="Max results")
@click.option("--offset", default=0, help="Start index")
def campaigns_list(limit: int, offset: int):
    """List all campaigns."""
    output(make_client().list_campaigns(limit=limit, offset=offset))


@campaigns.command("get")
@click.argument("campaign_id", type=int)
def campaigns_get(campaign_id: int):
    """Get a campaign by ID."""
    output(make_client().get_campaign(campaign_id))


@campaigns.command("find")
@click.option("--data", "data", default=None, help="Selector JSON (or - for stdin)")
def campaigns_find(data: str | None):
    """Find campaigns using a selector."""
    selector = read_json_input(data) if data or not sys.stdin.isatty() else {}
    output(make_client().find_campaigns(selector))


@campaigns.command("create")
@click.option("--data", "data", default=None, help="Campaign JSON (or - for stdin)")
def campaigns_create(data: str | None):
    """Create a campaign."""
    output(make_client().create_campaign(read_json_input(data)))


@campaigns.command("update")
@click.argument("campaign_id", type=int)
@click.option("--data", "data", default=None, help="Update JSON (or - for stdin)")
def campaigns_update(campaign_id: int, data: str | None):
    """Update a campaign."""
    output(make_client().update_campaign(campaign_id, read_json_input(data)))


@campaigns.command("delete")
@click.argument("campaign_id", type=int)
def campaigns_delete(campaign_id: int):
    """Delete a campaign."""
    output(make_client().delete_campaign(campaign_id))


# ── Budget Orders ──


@main.group("budget-orders")
def budget_orders():
    """Manage budget orders."""


@budget_orders.command("list")
@click.option("--limit", default=20, help="Max results")
@click.option("--offset", default=0, help="Start index")
def budget_orders_list(limit: int, offset: int):
    """List all budget orders."""
    output(make_client().list_budget_orders(limit=limit, offset=offset))


@budget_orders.command("get")
@click.argument("budget_order_id", type=int)
def budget_orders_get(budget_order_id: int):
    """Get a budget order by ID."""
    output(make_client().get_budget_order(budget_order_id))


@budget_orders.command("create")
@click.option("--data", "data", default=None, help="Budget order JSON (or - for stdin)")
def budget_orders_create(data: str | None):
    """Create a budget order."""
    output(make_client().create_budget_order(read_json_input(data)))


@budget_orders.command("update")
@click.argument("budget_order_id", type=int)
@click.option("--data", "data", default=None, help="Update JSON (or - for stdin)")
def budget_orders_update(budget_order_id: int, data: str | None):
    """Update a budget order."""
    output(make_client().update_budget_order(budget_order_id, read_json_input(data)))


# ── Ad Groups ──


@main.group()
def adgroups():
    """Manage ad groups."""


@adgroups.command("list")
@click.argument("campaign_id", type=int)
@click.option("--limit", default=20, help="Max results")
@click.option("--offset", default=0, help="Start index")
def adgroups_list(campaign_id: int, limit: int, offset: int):
    """List all ad groups in a campaign."""
    output(make_client().list_adgroups(campaign_id, limit=limit, offset=offset))


@adgroups.command("get")
@click.argument("campaign_id", type=int)
@click.argument("adgroup_id", type=int)
def adgroups_get(campaign_id: int, adgroup_id: int):
    """Get an ad group by ID."""
    output(make_client().get_adgroup(campaign_id, adgroup_id))


@adgroups.command("find")
@click.argument("campaign_id", type=int)
@click.option("--data", "data", default=None, help="Selector JSON (or - for stdin)")
def adgroups_find(campaign_id: int, data: str | None):
    """Find ad groups in a campaign using a selector."""
    selector = read_json_input(data) if data or not sys.stdin.isatty() else {}
    output(make_client().find_adgroups(campaign_id, selector))


@adgroups.command("find-org")
@click.option("--data", "data", default=None, help="Selector JSON (or - for stdin)")
def adgroups_find_org(data: str | None):
    """Find ad groups across the organization."""
    selector = read_json_input(data) if data or not sys.stdin.isatty() else {}
    output(make_client().find_adgroups_org(selector))


@adgroups.command("create")
@click.argument("campaign_id", type=int)
@click.option("--data", "data", default=None, help="Ad group JSON (or - for stdin)")
def adgroups_create(campaign_id: int, data: str | None):
    """Create an ad group in a campaign."""
    output(make_client().create_adgroup(campaign_id, read_json_input(data)))


@adgroups.command("update")
@click.argument("campaign_id", type=int)
@click.argument("adgroup_id", type=int)
@click.option("--data", "data", default=None, help="Update JSON (or - for stdin)")
def adgroups_update(campaign_id: int, adgroup_id: int, data: str | None):
    """Update an ad group."""
    output(make_client().update_adgroup(campaign_id, adgroup_id, read_json_input(data)))


@adgroups.command("delete")
@click.argument("campaign_id", type=int)
@click.argument("adgroup_id", type=int)
def adgroups_delete(campaign_id: int, adgroup_id: int):
    """Delete an ad group."""
    output(make_client().delete_adgroup(campaign_id, adgroup_id))


# ── Keywords ──


@main.group()
def keywords():
    """Manage targeting keywords."""


@keywords.command("list")
@click.argument("campaign_id", type=int)
@click.argument("adgroup_id", type=int)
@click.option("--limit", default=20, help="Max results")
@click.option("--offset", default=0, help="Start index")
def keywords_list(campaign_id: int, adgroup_id: int, limit: int, offset: int):
    """List targeting keywords in an ad group."""
    output(make_client().list_targeting_keywords(campaign_id, adgroup_id, limit=limit, offset=offset))


@keywords.command("get")
@click.argument("campaign_id", type=int)
@click.argument("adgroup_id", type=int)
@click.argument("keyword_id", type=int)
def keywords_get(campaign_id: int, adgroup_id: int, keyword_id: int):
    """Get a targeting keyword by ID."""
    output(make_client().get_targeting_keyword(campaign_id, adgroup_id, keyword_id))


@keywords.command("find")
@click.argument("campaign_id", type=int)
@click.option("--data", "data", default=None, help="Selector JSON (or - for stdin)")
def keywords_find(campaign_id: int, data: str | None):
    """Find targeting keywords in a campaign."""
    selector = read_json_input(data) if data or not sys.stdin.isatty() else {}
    output(make_client().find_targeting_keywords(campaign_id, selector))


@keywords.command("create")
@click.argument("campaign_id", type=int)
@click.argument("adgroup_id", type=int)
@click.option("--data", "data", default=None, help="Keywords JSON array (or - for stdin)")
def keywords_create(campaign_id: int, adgroup_id: int, data: str | None):
    """Create targeting keywords (bulk)."""
    output(make_client().create_targeting_keywords(campaign_id, adgroup_id, read_json_input(data)))


@keywords.command("update")
@click.argument("campaign_id", type=int)
@click.argument("adgroup_id", type=int)
@click.option("--data", "data", default=None, help="Keywords JSON array (or - for stdin)")
def keywords_update(campaign_id: int, adgroup_id: int, data: str | None):
    """Update targeting keywords (bulk)."""
    output(make_client().update_targeting_keywords(campaign_id, adgroup_id, read_json_input(data)))


@keywords.command("delete")
@click.argument("campaign_id", type=int)
@click.argument("adgroup_id", type=int)
@click.argument("keyword_id", type=int)
def keywords_delete(campaign_id: int, adgroup_id: int, keyword_id: int):
    """Delete a single targeting keyword."""
    output(make_client().delete_targeting_keyword(campaign_id, adgroup_id, keyword_id))


@keywords.command("delete-bulk")
@click.argument("campaign_id", type=int)
@click.argument("adgroup_id", type=int)
@click.option("--data", "data", default=None, help="Keyword IDs JSON array (or - for stdin)")
def keywords_delete_bulk(campaign_id: int, adgroup_id: int, data: str | None):
    """Delete targeting keywords (bulk)."""
    output(make_client().delete_targeting_keywords(campaign_id, adgroup_id, read_json_input(data)))


# ── Negative Keywords ──


@main.group("negative-keywords")
def negative_keywords():
    """Manage campaign and ad group negative keywords."""


@negative_keywords.command("list-campaign")
@click.argument("campaign_id", type=int)
def neg_kw_list_campaign(campaign_id: int):
    """List campaign-level negative keywords."""
    output(make_client().list_campaign_negative_keywords(campaign_id))


@negative_keywords.command("find-campaign")
@click.argument("campaign_id", type=int)
@click.option("--data", "data", default=None, help="Selector JSON (or - for stdin)")
def neg_kw_find_campaign(campaign_id: int, data: str | None):
    """Find campaign-level negative keywords."""
    selector = read_json_input(data) if data or not sys.stdin.isatty() else {}
    output(make_client().find_campaign_negative_keywords(campaign_id, selector))


@negative_keywords.command("get-campaign")
@click.argument("campaign_id", type=int)
@click.argument("keyword_id", type=int)
def neg_kw_get_campaign(campaign_id: int, keyword_id: int):
    """Get a campaign-level negative keyword."""
    output(make_client().get_campaign_negative_keyword(campaign_id, keyword_id))


@negative_keywords.command("create-campaign")
@click.argument("campaign_id", type=int)
@click.option("--data", "data", default=None, help="Keywords JSON array (or - for stdin)")
def neg_kw_create_campaign(campaign_id: int, data: str | None):
    """Create campaign-level negative keywords (bulk)."""
    output(make_client().create_campaign_negative_keywords(campaign_id, read_json_input(data)))


@negative_keywords.command("update-campaign")
@click.argument("campaign_id", type=int)
@click.option("--data", "data", default=None, help="Keywords JSON array (or - for stdin)")
def neg_kw_update_campaign(campaign_id: int, data: str | None):
    """Update campaign-level negative keywords (bulk)."""
    output(make_client().update_campaign_negative_keywords(campaign_id, read_json_input(data)))


@negative_keywords.command("delete-campaign")
@click.argument("campaign_id", type=int)
@click.option("--data", "data", default=None, help="Keyword IDs JSON array (or - for stdin)")
def neg_kw_delete_campaign(campaign_id: int, data: str | None):
    """Delete campaign-level negative keywords (bulk)."""
    output(make_client().delete_campaign_negative_keywords(campaign_id, read_json_input(data)))


@negative_keywords.command("list-adgroup")
@click.argument("campaign_id", type=int)
@click.argument("adgroup_id", type=int)
def neg_kw_list_adgroup(campaign_id: int, adgroup_id: int):
    """List ad group-level negative keywords."""
    output(make_client().list_adgroup_negative_keywords(campaign_id, adgroup_id))


@negative_keywords.command("find-adgroup")
@click.argument("campaign_id", type=int)
@click.argument("adgroup_id", type=int)
@click.option("--data", "data", default=None, help="Selector JSON (or - for stdin)")
def neg_kw_find_adgroup(campaign_id: int, adgroup_id: int, data: str | None):
    """Find ad group-level negative keywords."""
    selector = read_json_input(data) if data or not sys.stdin.isatty() else {}
    output(make_client().find_adgroup_negative_keywords(campaign_id, adgroup_id, selector))


@negative_keywords.command("get-adgroup")
@click.argument("campaign_id", type=int)
@click.argument("adgroup_id", type=int)
@click.argument("keyword_id", type=int)
def neg_kw_get_adgroup(campaign_id: int, adgroup_id: int, keyword_id: int):
    """Get an ad group-level negative keyword."""
    output(make_client().get_adgroup_negative_keyword(campaign_id, adgroup_id, keyword_id))


@negative_keywords.command("create-adgroup")
@click.argument("campaign_id", type=int)
@click.argument("adgroup_id", type=int)
@click.option("--data", "data", default=None, help="Keywords JSON array (or - for stdin)")
def neg_kw_create_adgroup(campaign_id: int, adgroup_id: int, data: str | None):
    """Create ad group-level negative keywords (bulk)."""
    output(make_client().create_adgroup_negative_keywords(campaign_id, adgroup_id, read_json_input(data)))


@negative_keywords.command("update-adgroup")
@click.argument("campaign_id", type=int)
@click.argument("adgroup_id", type=int)
@click.option("--data", "data", default=None, help="Keywords JSON array (or - for stdin)")
def neg_kw_update_adgroup(campaign_id: int, adgroup_id: int, data: str | None):
    """Update ad group-level negative keywords (bulk)."""
    output(make_client().update_adgroup_negative_keywords(campaign_id, adgroup_id, read_json_input(data)))


@negative_keywords.command("delete-adgroup")
@click.argument("campaign_id", type=int)
@click.argument("adgroup_id", type=int)
@click.option("--data", "data", default=None, help="Keyword IDs JSON array (or - for stdin)")
def neg_kw_delete_adgroup(campaign_id: int, adgroup_id: int, data: str | None):
    """Delete ad group-level negative keywords (bulk)."""
    output(make_client().delete_adgroup_negative_keywords(campaign_id, adgroup_id, read_json_input(data)))


# ── Ads ──


@main.group()
def ads():
    """Manage ads."""


@ads.command("list")
@click.argument("campaign_id", type=int)
@click.argument("adgroup_id", type=int)
def ads_list(campaign_id: int, adgroup_id: int):
    """List all ads in an ad group."""
    output(make_client().list_ads(campaign_id, adgroup_id))


@ads.command("get")
@click.argument("campaign_id", type=int)
@click.argument("adgroup_id", type=int)
@click.argument("ad_id", type=int)
def ads_get(campaign_id: int, adgroup_id: int, ad_id: int):
    """Get an ad by ID."""
    output(make_client().get_ad(campaign_id, adgroup_id, ad_id))


@ads.command("find")
@click.argument("campaign_id", type=int)
@click.option("--data", "data", default=None, help="Selector JSON (or - for stdin)")
def ads_find(campaign_id: int, data: str | None):
    """Find ads in a campaign."""
    selector = read_json_input(data) if data or not sys.stdin.isatty() else {}
    output(make_client().find_ads(campaign_id, selector))


@ads.command("find-org")
@click.option("--data", "data", default=None, help="Selector JSON (or - for stdin)")
def ads_find_org(data: str | None):
    """Find ads across the organization."""
    selector = read_json_input(data) if data or not sys.stdin.isatty() else {}
    output(make_client().find_ads_org(selector))


@ads.command("create")
@click.argument("campaign_id", type=int)
@click.argument("adgroup_id", type=int)
@click.option("--data", "data", default=None, help="Ad JSON (or - for stdin)")
def ads_create(campaign_id: int, adgroup_id: int, data: str | None):
    """Create an ad in an ad group."""
    output(make_client().create_ad(campaign_id, adgroup_id, read_json_input(data)))


@ads.command("update")
@click.argument("campaign_id", type=int)
@click.argument("adgroup_id", type=int)
@click.argument("ad_id", type=int)
@click.option("--data", "data", default=None, help="Update JSON (or - for stdin)")
def ads_update(campaign_id: int, adgroup_id: int, ad_id: int, data: str | None):
    """Update an ad."""
    output(make_client().update_ad(campaign_id, adgroup_id, ad_id, read_json_input(data)))


@ads.command("delete")
@click.argument("campaign_id", type=int)
@click.argument("adgroup_id", type=int)
@click.argument("ad_id", type=int)
def ads_delete(campaign_id: int, adgroup_id: int, ad_id: int):
    """Delete an ad."""
    output(make_client().delete_ad(campaign_id, adgroup_id, ad_id))


# ── Creatives ──


@main.group()
def creatives():
    """Manage creatives."""


@creatives.command("list")
def creatives_list():
    """List all creatives."""
    output(make_client().list_creatives())


@creatives.command("get")
@click.argument("creative_id", type=int)
def creatives_get(creative_id: int):
    """Get a creative by ID."""
    output(make_client().get_creative(creative_id))


@creatives.command("find")
@click.option("--data", "data", default=None, help="Selector JSON (or - for stdin)")
def creatives_find(data: str | None):
    """Find creatives using a selector."""
    selector = read_json_input(data) if data or not sys.stdin.isatty() else {}
    output(make_client().find_creatives(selector))


@creatives.command("create")
@click.option("--data", "data", default=None, help="Creative JSON (or - for stdin)")
def creatives_create(data: str | None):
    """Create a creative."""
    output(make_client().create_creative(read_json_input(data)))


# ── Apps ──


@main.group()
def apps():
    """Search and inspect apps."""


@apps.command("search")
@click.argument("query")
@click.option("--own", is_flag=True, help="Return only your own apps")
def apps_search(query: str, own: bool):
    """Search for iOS apps."""
    output(make_client().search_apps(query, return_own_apps=own))


@apps.command("get")
@click.argument("adam_id", type=int)
def apps_get(adam_id: int):
    """Get app details by Adam ID."""
    output(make_client().get_app(adam_id))


@apps.command("eligibility")
@click.argument("adam_id", type=int)
@click.option("--data", "data", default=None, help="Selector JSON (or - for stdin)")
def apps_eligibility(adam_id: int, data: str | None):
    """Check app eligibility for campaigns."""
    selector = read_json_input(data) if data or not sys.stdin.isatty() else {}
    output(make_client().find_app_eligibility(adam_id, selector))


# ── Geolocations ──


@main.group()
def geo():
    """Search geolocations."""


@geo.command("search")
@click.argument("query")
@click.option("--entity", default="Country", help="Entity type: Country, AdminArea, Locality")
@click.option("--limit", default=100, help="Max results")
def geo_search(query: str, entity: str, limit: int):
    """Search for geolocations."""
    output(make_client().search_geolocations(query, entity=entity, limit=limit))


@geo.command("get")
@click.argument("geo_id")
def geo_get(geo_id: str):
    """Get geolocation details by ID."""
    output(make_client().get_geolocations(geo_id))


# ── Reports ──


@main.group()
def reports():
    """Generate performance reports."""


@reports.command("campaigns")
@click.option("--data", "data", default=None, help="Report request JSON (or - for stdin)")
def reports_campaigns(data: str | None):
    """Get campaign-level reports."""
    output(make_client().get_campaign_reports(read_json_input(data)))


@reports.command("adgroups")
@click.argument("campaign_id", type=int)
@click.option("--data", "data", default=None, help="Report request JSON (or - for stdin)")
def reports_adgroups(campaign_id: int, data: str | None):
    """Get ad group-level reports for a campaign."""
    output(make_client().get_adgroup_reports(campaign_id, read_json_input(data)))


@reports.command("keywords")
@click.argument("campaign_id", type=int)
@click.option("--adgroup-id", default=None, type=int, help="Scope to a specific ad group")
@click.option("--data", "data", default=None, help="Report request JSON (or - for stdin)")
def reports_keywords(campaign_id: int, adgroup_id: int | None, data: str | None):
    """Get keyword-level reports."""
    payload = read_json_input(data)
    if adgroup_id:
        output(make_client().get_keyword_adgroup_reports(campaign_id, adgroup_id, payload))
    else:
        output(make_client().get_keyword_reports(campaign_id, payload))


@reports.command("searchterms")
@click.argument("campaign_id", type=int)
@click.option("--adgroup-id", default=None, type=int, help="Scope to a specific ad group")
@click.option("--data", "data", default=None, help="Report request JSON (or - for stdin)")
def reports_searchterms(campaign_id: int, adgroup_id: int | None, data: str | None):
    """Get search term-level reports."""
    payload = read_json_input(data)
    if adgroup_id:
        output(make_client().get_searchterm_adgroup_reports(campaign_id, adgroup_id, payload))
    else:
        output(make_client().get_searchterm_reports(campaign_id, payload))


@reports.command("ads")
@click.argument("campaign_id", type=int)
@click.option("--data", "data", default=None, help="Report request JSON (or - for stdin)")
def reports_ads(campaign_id: int, data: str | None):
    """Get ad-level reports for a campaign."""
    output(make_client().get_ad_reports(campaign_id, read_json_input(data)))


@reports.command("impression-share")
@click.option("--data", "data", default=None, help="Report request JSON (or - for stdin)")
def reports_impression_share_create(data: str | None):
    """Create an impression share report (returns report ID)."""
    output(make_client().create_impression_share_report(read_json_input(data)))


@reports.command("impression-share-get")
@click.argument("report_id")
def reports_impression_share_get(report_id: str):
    """Get a single impression share report."""
    output(make_client().get_impression_share_report(report_id))


@reports.command("impression-share-list")
def reports_impression_share_list():
    """List all impression share reports."""
    output(make_client().list_impression_share_reports())


# ── ACL ──


@main.group()
def acl():
    """Access control and user info."""


@acl.command("list")
def acl_list():
    """Get user ACL (roles and organizations)."""
    output(make_client().get_acl())


@acl.command("me")
def acl_me():
    """Get current API caller details."""
    output(make_client().get_me())


if __name__ == "__main__":
    main()

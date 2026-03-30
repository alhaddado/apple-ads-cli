"""Apple Ads Campaign Management API v5 client.

Wraps all API endpoints with typed methods. Returns raw JSON responses.
"""

import json
import time

import requests

from .auth import get_access_token, get_credential

BASE_URL = "https://api.searchads.apple.com/api/v5"
MAX_RETRIES = 4
INITIAL_BACKOFF = 2


class AppleAdsClient:
    def __init__(self, org_id: str | None = None, access_token: str | None = None):
        self.org_id = org_id or get_credential("org_id")
        self._access_token = access_token
        self._session = requests.Session()

    @property
    def access_token(self) -> str:
        if not self._access_token:
            self._access_token = get_access_token()
        return self._access_token

    def _headers(self, skip_org: bool = False) -> dict:
        h = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json",
        }
        if not skip_org and self.org_id:
            h["X-AP-Context"] = f"orgId={self.org_id}"
        return h

    def _request(
        self,
        method: str,
        path: str,
        params: dict | None = None,
        json_data: dict | list | None = None,
        skip_org: bool = False,
    ) -> dict:
        url = f"{BASE_URL}/{path.lstrip('/')}"
        backoff = INITIAL_BACKOFF
        last_exc = None

        for attempt in range(MAX_RETRIES + 1):
            try:
                resp = self._session.request(
                    method,
                    url,
                    headers=self._headers(skip_org=skip_org),
                    params=params,
                    json=json_data,
                    timeout=60,
                )
                if resp.status_code == 401:
                    self._access_token = get_access_token(force_refresh=True)
                    continue
                if resp.status_code == 429:
                    if attempt < MAX_RETRIES:
                        time.sleep(backoff)
                        backoff = min(backoff * 2, 16)
                        continue
                if resp.status_code >= 400:
                    try:
                        error_body = resp.json()
                    except Exception:
                        error_body = resp.text
                    raise requests.exceptions.HTTPError(
                        f"{resp.status_code} {resp.reason} for {resp.url}: {json.dumps(error_body, default=str)}",
                        response=resp,
                    )
                if resp.status_code == 204:
                    return {"data": None, "pagination": None, "error": None}
                return resp.json()
            except requests.exceptions.RequestException as e:
                last_exc = e
                if attempt < MAX_RETRIES:
                    time.sleep(backoff)
                    backoff = min(backoff * 2, 16)
                    continue
                raise

        raise last_exc  # type: ignore[misc]

    # ── ACL / Me ──

    def get_acl(self) -> dict:
        return self._request("GET", "/acls", skip_org=True)

    def get_me(self) -> dict:
        return self._request("GET", "/me", skip_org=True)

    # ── Campaigns ──

    def create_campaign(self, data: dict) -> dict:
        return self._request("POST", "/campaigns", json_data=data)

    def find_campaigns(self, selector: dict | None = None) -> dict:
        return self._request("POST", "/campaigns/find", json_data=selector or {})

    def get_campaign(self, campaign_id: int) -> dict:
        return self._request("GET", f"/campaigns/{campaign_id}")

    def list_campaigns(self, limit: int = 20, offset: int = 0) -> dict:
        return self._request("GET", "/campaigns", params={"limit": limit, "offset": offset})

    def update_campaign(self, campaign_id: int, data: dict) -> dict:
        return self._request("PUT", f"/campaigns/{campaign_id}", json_data=data)

    def delete_campaign(self, campaign_id: int) -> dict:
        return self._request("DELETE", f"/campaigns/{campaign_id}")

    # ── Budget Orders ──

    def create_budget_order(self, data: dict) -> dict:
        return self._request("POST", "/budgetorders", json_data=data)

    def get_budget_order(self, budget_order_id: int) -> dict:
        return self._request("GET", f"/budgetorders/{budget_order_id}")

    def list_budget_orders(self, limit: int = 20, offset: int = 0) -> dict:
        return self._request("GET", "/budgetorders", params={"limit": limit, "offset": offset})

    def update_budget_order(self, budget_order_id: int, data: dict) -> dict:
        return self._request("PUT", f"/budgetorders/{budget_order_id}", json_data=data)

    # ── Ad Groups ──

    def create_adgroup(self, campaign_id: int, data: dict) -> dict:
        return self._request("POST", f"/campaigns/{campaign_id}/adgroups", json_data=data)

    def find_adgroups(self, campaign_id: int, selector: dict | None = None) -> dict:
        return self._request("POST", f"/campaigns/{campaign_id}/adgroups/find", json_data=selector or {})

    def find_adgroups_org(self, selector: dict | None = None) -> dict:
        return self._request("POST", "/adgroups/find", json_data=selector or {})

    def get_adgroup(self, campaign_id: int, adgroup_id: int) -> dict:
        return self._request("GET", f"/campaigns/{campaign_id}/adgroups/{adgroup_id}")

    def list_adgroups(self, campaign_id: int, limit: int = 20, offset: int = 0) -> dict:
        return self._request(
            "GET", f"/campaigns/{campaign_id}/adgroups", params={"limit": limit, "offset": offset}
        )

    def update_adgroup(self, campaign_id: int, adgroup_id: int, data: dict) -> dict:
        return self._request("PUT", f"/campaigns/{campaign_id}/adgroups/{adgroup_id}", json_data=data)

    def delete_adgroup(self, campaign_id: int, adgroup_id: int) -> dict:
        return self._request("DELETE", f"/campaigns/{campaign_id}/adgroups/{adgroup_id}")

    # ── Targeting Keywords ──

    def create_targeting_keywords(self, campaign_id: int, adgroup_id: int, data: list[dict]) -> dict:
        return self._request(
            "POST", f"/campaigns/{campaign_id}/adgroups/{adgroup_id}/targetingkeywords/bulk", json_data=data
        )

    def find_targeting_keywords(self, campaign_id: int, selector: dict | None = None) -> dict:
        return self._request(
            "POST", f"/campaigns/{campaign_id}/adgroups/targetingkeywords/find", json_data=selector or {}
        )

    def get_targeting_keyword(self, campaign_id: int, adgroup_id: int, keyword_id: int) -> dict:
        return self._request(
            "GET", f"/campaigns/{campaign_id}/adgroups/{adgroup_id}/targetingkeywords/{keyword_id}"
        )

    def list_targeting_keywords(
        self, campaign_id: int, adgroup_id: int, limit: int = 20, offset: int = 0
    ) -> dict:
        return self._request(
            "GET",
            f"/campaigns/{campaign_id}/adgroups/{adgroup_id}/targetingkeywords",
            params={"limit": limit, "offset": offset},
        )

    def update_targeting_keywords(self, campaign_id: int, adgroup_id: int, data: list[dict]) -> dict:
        return self._request(
            "PUT", f"/campaigns/{campaign_id}/adgroups/{adgroup_id}/targetingkeywords/bulk", json_data=data
        )

    def delete_targeting_keywords(self, campaign_id: int, adgroup_id: int, keyword_ids: list[int]) -> dict:
        return self._request(
            "POST",
            f"/campaigns/{campaign_id}/adgroups/{adgroup_id}/targetingkeywords/delete/bulk",
            json_data=keyword_ids,
        )

    def delete_targeting_keyword(self, campaign_id: int, adgroup_id: int, keyword_id: int) -> dict:
        return self._request(
            "DELETE", f"/campaigns/{campaign_id}/adgroups/{adgroup_id}/targetingkeywords/{keyword_id}"
        )

    # ── Campaign Negative Keywords ──

    def create_campaign_negative_keywords(self, campaign_id: int, data: list[dict]) -> dict:
        return self._request(
            "POST", f"/campaigns/{campaign_id}/negativekeywords/bulk", json_data=data
        )

    def find_campaign_negative_keywords(self, campaign_id: int, selector: dict | None = None) -> dict:
        return self._request(
            "POST", f"/campaigns/{campaign_id}/negativekeywords/find", json_data=selector or {}
        )

    def get_campaign_negative_keyword(self, campaign_id: int, keyword_id: int) -> dict:
        return self._request("GET", f"/campaigns/{campaign_id}/negativekeywords/{keyword_id}")

    def list_campaign_negative_keywords(self, campaign_id: int) -> dict:
        return self._request("GET", f"/campaigns/{campaign_id}/negativekeywords")

    def update_campaign_negative_keywords(self, campaign_id: int, data: list[dict]) -> dict:
        return self._request(
            "PUT", f"/campaigns/{campaign_id}/negativekeywords/bulk", json_data=data
        )

    def delete_campaign_negative_keywords(self, campaign_id: int, keyword_ids: list[int]) -> dict:
        return self._request(
            "POST", f"/campaigns/{campaign_id}/negativekeywords/delete/bulk", json_data=keyword_ids
        )

    # ── Ad Group Negative Keywords ──

    def create_adgroup_negative_keywords(
        self, campaign_id: int, adgroup_id: int, data: list[dict]
    ) -> dict:
        return self._request(
            "POST",
            f"/campaigns/{campaign_id}/adgroups/{adgroup_id}/negativekeywords/bulk",
            json_data=data,
        )

    def find_adgroup_negative_keywords(
        self, campaign_id: int, adgroup_id: int, selector: dict | None = None
    ) -> dict:
        return self._request(
            "POST",
            f"/campaigns/{campaign_id}/adgroups/{adgroup_id}/negativekeywords/find",
            json_data=selector or {},
        )

    def get_adgroup_negative_keyword(
        self, campaign_id: int, adgroup_id: int, keyword_id: int
    ) -> dict:
        return self._request(
            "GET", f"/campaigns/{campaign_id}/adgroups/{adgroup_id}/negativekeywords/{keyword_id}"
        )

    def list_adgroup_negative_keywords(self, campaign_id: int, adgroup_id: int) -> dict:
        return self._request(
            "GET", f"/campaigns/{campaign_id}/adgroups/{adgroup_id}/negativekeywords"
        )

    def update_adgroup_negative_keywords(
        self, campaign_id: int, adgroup_id: int, data: list[dict]
    ) -> dict:
        return self._request(
            "PUT",
            f"/campaigns/{campaign_id}/adgroups/{adgroup_id}/negativekeywords/bulk",
            json_data=data,
        )

    def delete_adgroup_negative_keywords(
        self, campaign_id: int, adgroup_id: int, keyword_ids: list[int]
    ) -> dict:
        return self._request(
            "POST",
            f"/campaigns/{campaign_id}/adgroups/{adgroup_id}/negativekeywords/delete/bulk",
            json_data=keyword_ids,
        )

    # ── Ads ──

    def create_ad(self, campaign_id: int, adgroup_id: int, data: dict) -> dict:
        return self._request(
            "POST", f"/campaigns/{campaign_id}/adgroups/{adgroup_id}/ads", json_data=data
        )

    def find_ads(self, campaign_id: int, selector: dict | None = None) -> dict:
        return self._request(
            "POST", f"/campaigns/{campaign_id}/ads/find", json_data=selector or {}
        )

    def find_ads_org(self, selector: dict | None = None) -> dict:
        return self._request("POST", "/ads/find", json_data=selector or {})

    def get_ad(self, campaign_id: int, adgroup_id: int, ad_id: int) -> dict:
        return self._request(
            "GET", f"/campaigns/{campaign_id}/adgroups/{adgroup_id}/ads/{ad_id}"
        )

    def list_ads(self, campaign_id: int, adgroup_id: int) -> dict:
        return self._request("GET", f"/campaigns/{campaign_id}/adgroups/{adgroup_id}/ads")

    def update_ad(self, campaign_id: int, adgroup_id: int, ad_id: int, data: dict) -> dict:
        return self._request(
            "PUT", f"/campaigns/{campaign_id}/adgroups/{adgroup_id}/ads/{ad_id}", json_data=data
        )

    def delete_ad(self, campaign_id: int, adgroup_id: int, ad_id: int) -> dict:
        return self._request(
            "DELETE", f"/campaigns/{campaign_id}/adgroups/{adgroup_id}/ads/{ad_id}"
        )

    # ── Creatives ──

    def create_creative(self, data: dict) -> dict:
        return self._request("POST", "/creatives", json_data=data)

    def find_creatives(self, selector: dict | None = None) -> dict:
        return self._request("POST", "/creatives/find", json_data=selector or {})

    def get_creative(self, creative_id: int) -> dict:
        return self._request("GET", f"/creatives/{creative_id}")

    def list_creatives(self) -> dict:
        return self._request("GET", "/creatives")

    # ── Apps ──

    def search_apps(self, query: str, return_own_apps: bool = False) -> dict:
        params = {"query": query}
        if return_own_apps:
            params["returnOwnedApps"] = "true"
        return self._request("GET", "/search/apps", params=params)

    def get_app(self, adam_id: int) -> dict:
        return self._request("GET", f"/apps/{adam_id}")

    def find_app_eligibility(self, adam_id: int, selector: dict | None = None) -> dict:
        return self._request(
            "POST", f"/apps/{adam_id}/eligibilities/find", json_data=selector or {}
        )

    # ── Geolocations ──

    def search_geolocations(
        self, query: str, entity: str = "Country", limit: int = 100
    ) -> dict:
        return self._request(
            "GET", "/search/geo", params={"query": query, "entity": entity, "limit": limit}
        )

    def get_geolocations(self, geo_id: str) -> dict:
        return self._request("GET", f"/search/geo", params={"id": geo_id})

    # ── Reports ──

    def get_campaign_reports(self, data: dict) -> dict:
        return self._request("POST", "/reports/campaigns", json_data=data)

    def get_adgroup_reports(self, campaign_id: int, data: dict) -> dict:
        return self._request(
            "POST", f"/reports/campaigns/{campaign_id}/adgroups", json_data=data
        )

    def get_keyword_reports(self, campaign_id: int, data: dict) -> dict:
        return self._request(
            "POST", f"/reports/campaigns/{campaign_id}/keywords", json_data=data
        )

    def get_keyword_adgroup_reports(
        self, campaign_id: int, adgroup_id: int, data: dict
    ) -> dict:
        return self._request(
            "POST",
            f"/reports/campaigns/{campaign_id}/adgroups/{adgroup_id}/keywords",
            json_data=data,
        )

    def get_searchterm_reports(self, campaign_id: int, data: dict) -> dict:
        return self._request(
            "POST", f"/reports/campaigns/{campaign_id}/searchterms", json_data=data
        )

    def get_searchterm_adgroup_reports(
        self, campaign_id: int, adgroup_id: int, data: dict
    ) -> dict:
        return self._request(
            "POST",
            f"/reports/campaigns/{campaign_id}/adgroups/{adgroup_id}/searchterms",
            json_data=data,
        )

    def get_ad_reports(self, campaign_id: int, data: dict) -> dict:
        return self._request(
            "POST", f"/reports/campaigns/{campaign_id}/ads", json_data=data
        )

    # ── Impression Share Reports ──

    def create_impression_share_report(self, data: dict) -> dict:
        return self._request("POST", "/custom-reports", json_data=data)

    def get_impression_share_report(self, report_id: str) -> dict:
        return self._request("GET", f"/custom-reports/{report_id}")

    def list_impression_share_reports(self) -> dict:
        return self._request("GET", "/custom-reports")

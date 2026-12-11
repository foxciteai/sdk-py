import requests
import httpx
from typing import List, Optional, Dict, Any, Union
from . import models

class FoxciteException(Exception):
    def __init__(self, status_code: int, error_body: Any):
        self.status_code = status_code
        self.error_body = error_body
        super().__init__(f"Foxcite API Error [{status_code}]: {error_body}")

class BaseClient:
    def __init__(
        self,
        api_key: Optional[str] = None,
        auth_token: Optional[str] = None,
        base_url: str = "https://api.foxcite.com",
        headers: Optional[Dict[str, str]] = None
    ):
        self.api_key = api_key
        self.auth_token = auth_token
        self.base_url = base_url.rstrip("/")
        self.extra_headers = headers or {}

    def _get_headers(self, custom_headers: Optional[Dict[str, str]] = None) -> Dict[str, str]:
        headers = {
            "Content-Type": "application/json",
            **self.extra_headers,
            **(custom_headers or {})
        }
        auth = self.auth_token or self.api_key
        if auth:
            headers["Authorization"] = auth if auth.startswith("Bearer ") else f"Bearer {auth}"
        return headers


class Foxcite(BaseClient):
    """
    Synchronous Foxcite Client wrapping requests.Session for connection pooling.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.session = requests.Session()
        self.brands = BrandsResource(self)
        self.competitors = CompetitorsResource(self)
        self.audits = AuditsResource(self)
        self.playbooks = PlaybooksResource(self)
        self.queries = QueriesResource(self)
        self.agents = AgentsResource(self)
        self.billing = BillingResource(self)
        self.cli = CliResource(self)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    def close(self):
        self.session.close()

    def request(
        self,
        method: str,
        path: str,
        json: Optional[Any] = None,
        params: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None
    ) -> Any:
        url = f"{self.base_url}{path}"
        req_headers = self._get_headers(headers)
        
        response = self.session.request(
            method=method,
            url=url,
            json=json,
            params=params,
            headers=req_headers
        )
        
        if not response.ok:
            try:
                err = response.json()
            except ValueError:
                err = response.text
            raise FoxciteException(response.status_code, err)
            
        try:
            return response.json()
        except ValueError:
            return response.text


class AsyncFoxcite(BaseClient):
    """
    Asynchronous Foxcite Client wrapping httpx.AsyncClient for connection pooling.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.client_session = httpx.AsyncClient()
        self.brands = AsyncBrandsResource(self)
        self.competitors = AsyncCompetitorsResource(self)
        self.audits = AsyncAuditsResource(self)
        self.playbooks = AsyncPlaybooksResource(self)
        self.queries = AsyncQueriesResource(self)
        self.agents = AsyncAgentsResource(self)
        self.billing = AsyncBillingResource(self)
        self.cli = AsyncCliResource(self)

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()

    async def close(self):
        await self.client_session.aclose()

    async def request(
        self,
        method: str,
        path: str,
        json: Optional[Any] = None,
        params: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None
    ) -> Any:
        url = f"{self.base_url}{path}"
        req_headers = self._get_headers(headers)
        
        response = await self.client_session.request(
            method=method,
            url=url,
            json=json,
            params=params,
            headers=req_headers
        )
        
        if not response.is_success:
            try:
                err = response.json()
            except ValueError:
                err = response.text
            raise FoxciteException(response.status_code, err)
            
        try:
            return response.json()
        except ValueError:
            return response.text


# --- Logical Resources (Synchronous) ---

class BrandsResource:
    def __init__(self, client: Foxcite):
        self.client = client

    def list(self) -> List[models.Brand]:
        data = self.client.request("GET", "/brands")
        return [models.Brand(**x) for x in data]

    def create(self, name: str, domain: str, niche: str) -> models.Brand:
        payload = {"name": name, "domain": domain, "niche": niche}
        data = self.client.request("POST", "/brands", json=payload)
        return models.Brand(**data)

    def get(self, brand_id: str) -> models.Brand:
        data = self.client.request("GET", f"/brands/{brand_id}")
        return models.Brand(**data)

    def update(self, brand_id: str, agent_automation_enabled: Optional[bool] = None, name: Optional[str] = None, domain: Optional[str] = None, niche: Optional[str] = None) -> models.Brand:
        payload = {}
        if agent_automation_enabled is not None:
            payload["agent_automation_enabled"] = agent_automation_enabled
        if name is not None:
            payload["name"] = name
        if domain is not None:
            payload["domain"] = domain
        if niche is not None:
            payload["niche"] = niche
        data = self.client.request("PATCH", f"/brands/{brand_id}", json=payload)
        return models.Brand(**data)

    def delete(self, brand_id: str, dry_run: bool = False) -> Dict[str, Any]:
        """Permanently delete a brand you own and free its plan slot. dry_run=True only reports what would go."""
        return self.client.request("DELETE", f"/brands/{brand_id}", params={"dry_run": "true"} if dry_run else None)

    def update_settings(self, brand_id: str, weekly_scan_enabled: bool, target_llms: str, daily_scan_enabled: Optional[bool] = False, gsc_property: Optional[str] = None, gsc_verified: Optional[bool] = False) -> models.Brand:
        payload = {
            "weekly_scan_enabled": weekly_scan_enabled,
            "target_llms": target_llms,
            "daily_scan_enabled": daily_scan_enabled,
            "gsc_property": gsc_property,
            "gsc_verified": gsc_verified
        }
        data = self.client.request("PUT", f"/brands/{brand_id}/settings", json=payload)
        return models.Brand(**data)

    def get_gsc_properties(self, brand_id: str) -> List[str]:
        data = self.client.request("GET", f"/brands/{brand_id}/gsc/properties")
        return data.get("properties", [])

    def verify_gsc(self, brand_id: str, property_url: str) -> models.Brand:
        data = self.client.request("POST", f"/brands/{brand_id}/gsc/verify", json={"property_url": property_url})
        return models.Brand(**data)

    def disconnect_gsc(self, brand_id: str) -> models.Brand:
        data = self.client.request("DELETE", f"/brands/{brand_id}/gsc/disconnect")
        return models.Brand(**data)

    def get_gsc_analytics(self, brand_id: str) -> Dict[str, Any]:
        return self.client.request("GET", f"/brands/{brand_id}/gsc/analytics")

    def get_dashboard(self, brand_id: str) -> Dict[str, Any]:
        return self.client.request("GET", f"/brands/{brand_id}/dashboard")


class CompetitorsResource:
    def __init__(self, client: Foxcite):
        self.client = client

    def list(self, brand_id: str) -> models.CompetitorsResponse:
        data = self.client.request("GET", f"/brands/{brand_id}/competitors")
        return models.CompetitorsResponse(**data)

    def add(self, brand_id: str, name: str, domain: str) -> models.Competitor:
        data = self.client.request("POST", f"/brands/{brand_id}/competitors", json={"name": name, "domain": domain})
        return models.Competitor(**data)

    def ignore(self, brand_id: str, competitor_id: str) -> Dict[str, str]:
        return self.client.request("PATCH", f"/brands/{brand_id}/competitors/{competitor_id}/ignore")

    def get_mentions(self, brand_id: str, competitor_id: str) -> List[Dict[str, Any]]:
        return self.client.request("GET", f"/brands/{brand_id}/competitors/{competitor_id}/mentions")

    def get_source_dossiers(self, brand_id: str, competitor_id: str) -> List[Dict[str, Any]]:
        return self.client.request("GET", f"/brands/{brand_id}/competitors/{competitor_id}/source-dossiers")


class AuditsResource:
    def __init__(self, client: Foxcite):
        self.client = client

    def quick_audit(self, name: str, domain: str, niche: str, engines: str = "Claude,ChatGPT", query: Optional[str] = None) -> models.QuickAuditResponse:
        payload = {"name": name, "domain": domain, "niche": niche, "engines": engines, "query": query}
        data = self.client.request("POST", "/quick-audit", json=payload)
        return models.QuickAuditResponse(**data)

    def full_audit(self, name: str, domain: str, niche: str, engines: str = "Claude,ChatGPT", query: Optional[str] = None) -> models.QuickAuditResponse:
        payload = {"name": name, "domain": domain, "niche": niche, "engines": engines, "query": query}
        data = self.client.request("POST", "/full-audit", json=payload)
        return models.QuickAuditResponse(**data)

    def get_report(self, scan_id: str) -> models.ReportDetailResponse:
        data = self.client.request("GET", f"/reports/{scan_id}")
        return models.ReportDetailResponse(**data)

    def get_public_report(self, scan_id: str) -> models.ReportDetailResponse:
        data = self.client.request("GET", f"/public/reports/{scan_id}")
        return models.ReportDetailResponse(**data)

    def delete_report(self, scan_id: str) -> Dict[str, str]:
        return self.client.request("DELETE", f"/reports/{scan_id}")

    def list_reports(self, brand_id: str) -> List[Dict[str, Any]]:
        return self.client.request("GET", f"/brands/{brand_id}/reports")

    def get_adjacent_reports(self, brand_id: str, current_scan_id: str) -> Dict[str, Any]:
        return self.client.request("GET", f"/brands/{brand_id}/scans/adjacent", params={"current_scan_id": current_scan_id})

    def estimate_cost(self, query: str, engines: List[str]) -> Dict[str, Any]:
        return self.client.request("POST", "/estimate-cost", json={"query": query, "engines": engines})


class PlaybooksResource:
    def __init__(self, client: Foxcite):
        self.client = client

    def list(self, brand_id: str) -> List[models.PlaybookSummary]:
        data = self.client.request("GET", f"/brands/{brand_id}/playbooks")
        return [models.PlaybookSummary(**x) for x in data]

    def get(self, brand_id: str, playbook_id: str) -> models.PlaybookDetailResponse:
        data = self.client.request("GET", f"/brands/{brand_id}/playbooks/{playbook_id}")
        return models.PlaybookDetailResponse(**data)

    def get_public(self, playbook_id: str) -> models.PlaybookDetailResponse:
        data = self.client.request("GET", f"/public/playbooks/{playbook_id}")
        return models.PlaybookDetailResponse(**data)

    def create_from_scan(self, brand_id: str, scan_id: str, engine: str, cited_source_id: Optional[str] = None) -> models.PlaybookDetailResponse:
        payload = {"scan_id": scan_id, "engine": engine, "cited_source_id": cited_source_id}
        data = self.client.request("POST", f"/brands/{brand_id}/playbooks/from-scan", json=payload)
        return models.PlaybookDetailResponse(**data)

    def get_playbooks_for_scan(self, brand_id: str, scan_id: str) -> List[Dict[str, Any]]:
        return self.client.request("GET", f"/brands/{brand_id}/playbooks/scan/{scan_id}")


class QueriesResource:
    def __init__(self, client: Foxcite):
        self.client = client

    def list_tracked(self, brand_id: str) -> List[Dict[str, Any]]:
        return self.client.request("GET", f"/brands/{brand_id}/keywords")

    def toggle_tracking(self, brand_id: str, query: str, enabled: bool) -> Dict[str, Any]:
        return self.client.request("POST", f"/brands/{brand_id}/toggle-query-tracking", json={"query": query, "enabled": enabled})

    def get_keyword_metrics(self, brand_id: str, keywords: List[str], country: str = "us", currency: str = "usd", data_source: str = "gkp") -> Dict[str, Any]:
        payload = {"keywords": keywords, "country": country, "currency": currency, "dataSource": data_source}
        return self.client.request("POST", f"/brands/{brand_id}/keywords/data", json=payload)

    def get_opportunities(self, brand_id: str, query: str) -> models.OpportunitiesResponse:
        data = self.client.request("POST", f"/brands/{brand_id}/queries/opportunities", json={"query": query})
        return models.OpportunitiesResponse(**data)

    def trigger_classification(self, brand_id: str) -> Dict[str, str]:
        return self.client.request("POST", f"/brands/{brand_id}/queries/classify")

    def get_suggestions(self, brand_id: str) -> List[str]:
        return self.client.request("GET", f"/brands/{brand_id}/suggestions")


class AgentsResource:
    def __init__(self, client: Foxcite):
        self.client = client

    def get_status(self, brand_id: str) -> models.AgentsStatusResponse:
        data = self.client.request("GET", f"/brands/{brand_id}/agents")
        return models.AgentsStatusResponse(**data)

    def trigger(self, brand_id: str, agent_id: str, scan_id: Optional[str] = None) -> Dict[str, Any]:
        return self.client.request("POST", f"/brands/{brand_id}/agents/trigger", json={"agent_id": agent_id, "scan_id": scan_id})

    def deconstruct_competitor(self, brand_id: str, cited_source_id: str) -> Dict[str, Any]:
        return self.client.request("POST", f"/brands/{brand_id}/agent/deconstruct", json={"cited_source_id": cited_source_id})

    def chat(self, message: str, system_prompt: Optional[str] = None, model: str = "deepseek/deepseek-v4-flash", conversation_history: Optional[List[Any]] = None) -> Dict[str, Any]:
        payload = {"message": message, "system_prompt": system_prompt, "model": model, "conversation_history": conversation_history}
        return self.client.request("POST", "/agent/chat", json=payload)

    def judge(self, agent_outputs: List[Any], criteria: str = "Synthesize the best strategy.", context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        payload = {"agent_outputs": agent_outputs, "criteria": criteria, "context": context or {}}
        return self.client.request("POST", "/agent/judge", json=payload)


class BillingResource:
    def __init__(self, client: Foxcite):
        self.client = client

    def get_profile(self) -> models.UserProfileResponse:
        data = self.client.request("GET", "/user/profile")
        return models.UserProfileResponse(**data)

    def update_profile(self, full_name: Optional[str] = None, company_name: Optional[str] = None, industry: Optional[str] = None) -> models.UserProfileResponse:
        payload = {}
        if full_name is not None:
            payload["full_name"] = full_name
        if company_name is not None:
            payload["company_name"] = company_name
        if industry is not None:
            payload["industry"] = industry
        data = self.client.request("PATCH", "/user/profile", json=payload)
        return models.UserProfileResponse(**data)

    def get_credits_ledger(self, limit: int = 100, offset: int = 0) -> models.CreditLedgerResponse:
        data = self.client.request("GET", "/user/credits/ledger", params={"limit": limit, "offset": offset})
        return models.CreditLedgerResponse(**data)

    def recharge_credits(self, user_id: str, amount_usdc: float, payment_token: Optional[str] = None) -> Dict[str, Any]:
        payload = {"user_id": user_id, "amount_usdc": amount_usdc, "payment_token": payment_token}
        return self.client.request("POST", "/credits/recharge", json=payload)

    def get_pricing_plans(self) -> Dict[str, Any]:
        return self.client.request("GET", "/settings/pricing-plans")

    def get_pricing_settings(self) -> Dict[str, Any]:
        return self.client.request("GET", "/settings/pricing")

    def get_checkout_url(self, plan_name: str) -> Dict[str, str]:
        return self.client.request("POST", "/billing/checkout", json={"plan_name": plan_name})

    def get_recharge_checkout_url(self, pack_id: str) -> Dict[str, str]:
        return self.client.request("POST", "/billing/recharge-checkout", json={"pack_id": pack_id})

    def get_portal_url(self) -> Dict[str, str]:
        return self.client.request("POST", "/billing/portal")


class CliResource:
    def __init__(self, client: Foxcite):
        self.client = client

    def analyze(self, domain: str, niche: str, brand: Optional[str] = None, queries: Optional[Dict[str, Any]] = None, engines: Optional[List[str]] = None, pages: Optional[List[Any]] = None) -> Dict[str, Any]:
        payload = {"domain": domain, "niche": niche, "brand": brand, "queries": queries or {}, "engines": engines or ["Claude", "ChatGPT"], "pages": pages or []}
        return self.client.request("POST", "/cli/analyze", json=payload)

    def create_api_key(self, name: Optional[str] = None) -> Dict[str, Any]:
        return self.client.request("POST", "/cli/api-keys", json={"name": name})

    def list_api_keys(self) -> List[Dict[str, Any]]:
        return self.client.request("GET", "/cli/api-keys")

    def delete_api_key(self, key_id: str) -> Dict[str, str]:
        return self.client.request("DELETE", f"/cli/api-keys/{key_id}")


# --- Logical Resources (Asynchronous) ---

class AsyncBrandsResource:
    def __init__(self, client: AsyncFoxcite):
        self.client = client

    async def list(self) -> List[models.Brand]:
        data = await self.client.request("GET", "/brands")
        return [models.Brand(**x) for x in data]

    async def create(self, name: str, domain: str, niche: str) -> models.Brand:
        payload = {"name": name, "domain": domain, "niche": niche}
        data = await self.client.request("POST", "/brands", json=payload)
        return models.Brand(**data)

    async def get(self, brand_id: str) -> models.Brand:
        data = await self.client.request("GET", f"/brands/{brand_id}")
        return models.Brand(**data)

    async def update(self, brand_id: str, agent_automation_enabled: Optional[bool] = None, name: Optional[str] = None, domain: Optional[str] = None, niche: Optional[str] = None) -> models.Brand:
        payload = {}
        if agent_automation_enabled is not None:
            payload["agent_automation_enabled"] = agent_automation_enabled
        if name is not None:
            payload["name"] = name
        if domain is not None:
            payload["domain"] = domain
        if niche is not None:
            payload["niche"] = niche
        data = await self.client.request("PATCH", f"/brands/{brand_id}", json=payload)
        return models.Brand(**data)

    async def delete(self, brand_id: str, dry_run: bool = False) -> Dict[str, Any]:
        """Permanently delete a brand you own and free its plan slot. dry_run=True only reports what would go."""
        return await self.client.request("DELETE", f"/brands/{brand_id}", params={"dry_run": "true"} if dry_run else None)

    async def update_settings(self, brand_id: str, weekly_scan_enabled: bool, target_llms: str, daily_scan_enabled: Optional[bool] = False, gsc_property: Optional[str] = None, gsc_verified: Optional[bool] = False) -> models.Brand:
        payload = {
            "weekly_scan_enabled": weekly_scan_enabled,
            "target_llms": target_llms,
            "daily_scan_enabled": daily_scan_enabled,
            "gsc_property": gsc_property,
            "gsc_verified": gsc_verified
        }
        data = await self.client.request("PUT", f"/brands/{brand_id}/settings", json=payload)
        return models.Brand(**data)

    async def get_gsc_properties(self, brand_id: str) -> List[str]:
        data = await self.client.request("GET", f"/brands/{brand_id}/gsc/properties")
        return data.get("properties", [])

    async def verify_gsc(self, brand_id: str, property_url: str) -> models.Brand:
        data = await self.client.request("POST", f"/brands/{brand_id}/gsc/verify", json={"property_url": property_url})
        return models.Brand(**data)

    async def disconnect_gsc(self, brand_id: str) -> models.Brand:
        data = await self.client.request("DELETE", f"/brands/{brand_id}/gsc/disconnect")
        return models.Brand(**data)

    async def get_gsc_analytics(self, brand_id: str) -> Dict[str, Any]:
        return await self.client.request("GET", f"/brands/{brand_id}/gsc/analytics")

    async def get_dashboard(self, brand_id: str) -> Dict[str, Any]:
        return await self.client.request("GET", f"/brands/{brand_id}/dashboard")


class AsyncCompetitorsResource:
    def __init__(self, client: AsyncFoxcite):
        self.client = client

    async def list(self, brand_id: str) -> models.CompetitorsResponse:
        data = await self.client.request("GET", f"/brands/{brand_id}/competitors")
        return models.CompetitorsResponse(**data)

    async def add(self, brand_id: str, name: str, domain: str) -> models.Competitor:
        data = await self.client.request("POST", f"/brands/{brand_id}/competitors", json={"name": name, "domain": domain})
        return models.Competitor(**data)

    async def ignore(self, brand_id: str, competitor_id: str) -> Dict[str, str]:
        return await self.client.request("PATCH", f"/brands/{brand_id}/competitors/{competitor_id}/ignore")

    async def get_mentions(self, brand_id: str, competitor_id: str) -> List[Dict[str, Any]]:
        return await self.client.request("GET", f"/brands/{brand_id}/competitors/{competitor_id}/mentions")

    async def get_source_dossiers(self, brand_id: str, competitor_id: str) -> List[Dict[str, Any]]:
        return await self.client.request("GET", f"/brands/{brand_id}/competitors/{competitor_id}/source-dossiers")


class AsyncAuditsResource:
    def __init__(self, client: AsyncFoxcite):
        self.client = client

    async def quick_audit(self, name: str, domain: str, niche: str, engines: str = "Claude,ChatGPT", query: Optional[str] = None) -> models.QuickAuditResponse:
        payload = {"name": name, "domain": domain, "niche": niche, "engines": engines, "query": query}
        data = await self.client.request("POST", "/quick-audit", json=payload)
        return models.QuickAuditResponse(**data)

    async def full_audit(self, name: str, domain: str, niche: str, engines: str = "Claude,ChatGPT", query: Optional[str] = None) -> models.QuickAuditResponse:
        payload = {"name": name, "domain": domain, "niche": niche, "engines": engines, "query": query}
        data = await self.client.request("POST", "/full-audit", json=payload)
        return models.QuickAuditResponse(**data)

    async def get_report(self, scan_id: str) -> models.ReportDetailResponse:
        data = await self.client.request("GET", f"/reports/{scan_id}")
        return models.ReportDetailResponse(**data)

    async def get_public_report(self, scan_id: str) -> models.ReportDetailResponse:
        data = await self.client.request("GET", f"/public/reports/{scan_id}")
        return models.ReportDetailResponse(**data)

    async def delete_report(self, scan_id: str) -> Dict[str, str]:
        return await self.client.request("DELETE", f"/reports/{scan_id}")

    async def list_reports(self, brand_id: str) -> List[Dict[str, Any]]:
        return await self.client.request("GET", f"/brands/{brand_id}/reports")

    async def get_adjacent_reports(self, brand_id: str, current_scan_id: str) -> Dict[str, Any]:
        return await self.client.request("GET", f"/brands/{brand_id}/scans/adjacent", params={"current_scan_id": current_scan_id})

    async def estimate_cost(self, query: str, engines: List[str]) -> Dict[str, Any]:
        return await self.client.request("POST", "/estimate-cost", json={"query": query, "engines": engines})


class AsyncPlaybooksResource:
    def __init__(self, client: AsyncFoxcite):
        self.client = client

    async def list(self, brand_id: str) -> List[models.PlaybookSummary]:
        data = await self.client.request("GET", f"/brands/{brand_id}/playbooks")
        return [models.PlaybookSummary(**x) for x in data]

    async def get(self, brand_id: str, playbook_id: str) -> models.PlaybookDetailResponse:
        data = await self.client.request("GET", f"/brands/{brand_id}/playbooks/{playbook_id}")
        return models.PlaybookDetailResponse(**data)

    async def get_public(self, playbook_id: str) -> models.PlaybookDetailResponse:
        data = await self.client.request("GET", f"/public/playbooks/{playbook_id}")
        return models.PlaybookDetailResponse(**data)

    async def create_from_scan(self, brand_id: str, scan_id: str, engine: str, cited_source_id: Optional[str] = None) -> models.PlaybookDetailResponse:
        payload = {"scan_id": scan_id, "engine": engine, "cited_source_id": cited_source_id}
        data = await self.client.request("POST", f"/brands/{brand_id}/playbooks/from-scan", json=payload)
        return models.PlaybookDetailResponse(**data)

    async def get_playbooks_for_scan(self, brand_id: str, scan_id: str) -> List[Dict[str, Any]]:
        return await self.client.request("GET", f"/brands/{brand_id}/playbooks/scan/{scan_id}")


class AsyncQueriesResource:
    def __init__(self, client: AsyncFoxcite):
        self.client = client

    async def list_tracked(self, brand_id: str) -> List[Dict[str, Any]]:
        return await self.client.request("GET", f"/brands/{brand_id}/keywords")

    async def toggle_tracking(self, brand_id: str, query: str, enabled: bool) -> Dict[str, Any]:
        return await self.client.request("POST", f"/brands/{brand_id}/toggle-query-tracking", json={"query": query, "enabled": enabled})

    async def get_keyword_metrics(self, brand_id: str, keywords: List[str], country: str = "us", currency: str = "usd", data_source: str = "gkp") -> Dict[str, Any]:
        payload = {"keywords": keywords, "country": country, "currency": currency, "dataSource": data_source}
        return await self.client.request("POST", f"/brands/{brand_id}/keywords/data", json=payload)

    async def get_opportunities(self, brand_id: str, query: str) -> models.OpportunitiesResponse:
        data = await self.client.request("POST", f"/brands/{brand_id}/queries/opportunities", json={"query": query})
        return models.OpportunitiesResponse(**data)

    async def trigger_classification(self, brand_id: str) -> Dict[str, str]:
        return await self.client.request("POST", f"/brands/{brand_id}/queries/classify")

    async def get_suggestions(self, brand_id: str) -> List[str]:
        return await self.client.request("GET", f"/brands/{brand_id}/suggestions")


class AsyncAgentsResource:
    def __init__(self, client: AsyncFoxcite):
        self.client = client

    async def get_status(self, brand_id: str) -> models.AgentsStatusResponse:
        data = await self.client.request("GET", f"/brands/{brand_id}/agents")
        return models.AgentsStatusResponse(**data)

    async def trigger(self, brand_id: str, agent_id: str, scan_id: Optional[str] = None) -> Dict[str, Any]:
        return await self.client.request("POST", f"/brands/{brand_id}/agents/trigger", json={"agent_id": agent_id, "scan_id": scan_id})

    async def deconstruct_competitor(self, brand_id: str, cited_source_id: str) -> Dict[str, Any]:
        return await self.client.request("POST", f"/brands/{brand_id}/agent/deconstruct", json={"cited_source_id": cited_source_id})

    async def chat(self, message: str, system_prompt: Optional[str] = None, model: str = "deepseek/deepseek-v4-flash", conversation_history: Optional[List[Any]] = None) -> Dict[str, Any]:
        payload = {"message": message, "system_prompt": system_prompt, "model": model, "conversation_history": conversation_history}
        return await self.client.request("POST", "/agent/chat", json=payload)

    async def judge(self, agent_outputs: List[Any], criteria: str = "Synthesize the best strategy.", context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        payload = {"agent_outputs": agent_outputs, "criteria": criteria, "context": context or {}}
        return await self.client.request("POST", "/agent/judge", json=payload)


class AsyncBillingResource:
    def __init__(self, client: AsyncFoxcite):
        self.client = client

    async def get_profile(self) -> models.UserProfileResponse:
        data = await self.client.request("GET", "/user/profile")
        return models.UserProfileResponse(**data)

    async def update_profile(self, full_name: Optional[str] = None, company_name: Optional[str] = None, industry: Optional[str] = None) -> models.UserProfileResponse:
        payload = {}
        if full_name is not None:
            payload["full_name"] = full_name
        if company_name is not None:
            payload["company_name"] = company_name
        if industry is not None:
            payload["industry"] = industry
        data = await self.client.request("PATCH", "/user/profile", json=payload)
        return models.UserProfileResponse(**data)

    async def get_credits_ledger(self, limit: int = 100, offset: int = 0) -> models.CreditLedgerResponse:
        data = await self.client.request("GET", "/user/credits/ledger", params={"limit": limit, "offset": offset})
        return models.CreditLedgerResponse(**data)

    async def recharge_credits(self, user_id: str, amount_usdc: float, payment_token: Optional[str] = None) -> Dict[str, Any]:
        payload = {"user_id": user_id, "amount_usdc": amount_usdc, "payment_token": payment_token}
        return await self.client.request("POST", "/credits/recharge", json=payload)

    async def get_pricing_plans(self) -> Dict[str, Any]:
        return await self.client.request("GET", "/settings/pricing-plans")

    async def get_pricing_settings(self) -> Dict[str, Any]:
        return await self.client.request("GET", "/settings/pricing")

    async def get_checkout_url(self, plan_name: str) -> Dict[str, str]:
        return await self.client.request("POST", "/billing/checkout", json={"plan_name": plan_name})

    async def get_recharge_checkout_url(self, pack_id: str) -> Dict[str, str]:
        return await self.client.request("POST", "/billing/recharge-checkout", json={"pack_id": pack_id})

    async def get_portal_url(self) -> Dict[str, str]:
        return await self.client.request("POST", "/billing/portal")


class AsyncCliResource:
    def __init__(self, client: AsyncFoxcite):
        self.client = client

    async def analyze(self, domain: str, niche: str, brand: Optional[str] = None, queries: Optional[Dict[str, Any]] = None, engines: Optional[List[str]] = None, pages: Optional[List[Any]] = None) -> Dict[str, Any]:
        payload = {"domain": domain, "niche": niche, "brand": brand, "queries": queries or {}, "engines": engines or ["Claude", "ChatGPT"], "pages": pages or []}
        return await self.client.request("POST", "/cli/analyze", json=payload)

    async def create_api_key(self, name: Optional[str] = None) -> Dict[str, Any]:
        return await self.client.request("POST", "/cli/api-keys", json={"name": name})

    async def list_api_keys(self) -> List[Dict[str, Any]]:
        return await self.client.request("GET", "/cli/api-keys")

    async def delete_api_key(self, key_id: str) -> Dict[str, str]:
        return await self.client.request("DELETE", f"/cli/api-keys/{key_id}")

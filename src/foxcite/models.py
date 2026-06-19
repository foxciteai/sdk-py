from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime
import uuid

# Re-usable schemas matching backend FastAPI responses and models
class User(BaseModel):
    id: uuid.UUID
    email: str
    wallet_address: Optional[str] = None
    full_name: Optional[str] = None
    company_name: Optional[str] = None
    industry: Optional[str] = None
    credits: int
    agent_tokens: int
    subscription_tier: str
    stripe_customer_id: Optional[str] = None
    stripe_subscription_id: Optional[str] = None
    affiliate_code: Optional[str] = None
    created_at: datetime
    updated_at: datetime

class UserProfileResponse(BaseModel):
    id: str
    email: str
    full_name: Optional[str] = None
    company_name: Optional[str] = None
    industry: Optional[str] = None
    affiliate_code: Optional[str] = None
    credits: int
    subscription_tier: str
    stripe_customer_id: Optional[str] = None
    stripe_subscription_id: Optional[str] = None
    created_at: datetime

class UserProfileUpdateInput(BaseModel):
    full_name: Optional[str] = None
    company_name: Optional[str] = None
    industry: Optional[str] = None

class Brand(BaseModel):
    id: uuid.UUID
    name: str
    slug: Optional[str] = None
    domain: str
    niche: str
    weekly_scan_enabled: bool
    daily_scan_enabled: bool
    daily_tracked_queries: Optional[str] = "[]"
    target_llms: str
    gsc_property: Optional[str] = None
    gsc_verified: bool
    agent_automation_enabled: bool
    agent_anomaly_last_run: Optional[datetime] = None
    agent_discovery_last_run: Optional[datetime] = None
    agent_recovery_last_run: Optional[datetime] = None
    user_id: Optional[uuid.UUID] = None

class Competitor(BaseModel):
    id: uuid.UUID
    name: str
    domain: str
    is_ignored: bool
    brand_id: uuid.UUID

class CompetitorVisibility(BaseModel):
    id: uuid.UUID
    name: str
    domain: str
    visibility_score: int
    lost_queries: int
    engine_breakdown: Dict[str, int]
    top_url: Optional[str] = None
    first_seen: Optional[datetime] = None
    last_seen: Optional[datetime] = None

class CompetitorsResponse(BaseModel):
    brand_visibility: int
    competitors: List[CompetitorVisibility]

class QuickAuditResponse(BaseModel):
    scan_id: uuid.UUID
    brand_id: uuid.UUID
    brand_slug: str
    status: str

class AuditResultItem(BaseModel):
    engine: str
    is_cited: bool
    response_text: Optional[str] = None
    cited_urls: Any
    timestamp: datetime

class ReportDetailResponse(BaseModel):
    id: uuid.UUID
    status: str
    timestamp: datetime
    brand_name: str
    domain: str
    brand_id: uuid.UUID
    daily_scan_enabled: bool
    weekly_scan_enabled: bool
    target_llms: str
    gsc_property: Optional[str] = None
    gsc_verified: bool
    query: str
    citationRate: int
    results: List[AuditResultItem]

class OpportunityScored(BaseModel):
    keyword: str
    volume: int
    cpc: float
    competition: float
    opportunity_score: float
    is_seed: bool

class OpportunitiesResponse(BaseModel):
    seed_query: str
    seed_score: float
    opportunities: List[OpportunityScored]
    credits_deducted: int
    remaining_credits: int

class PlaybookSummary(BaseModel):
    id: uuid.UUID
    status: str
    target_query: str
    target_engine: str
    created_at: Optional[datetime] = None
    competitor: Optional[Dict[str, Any]] = None
    cited_source: Optional[Dict[str, Any]] = None

class PlaybookDetailResponse(BaseModel):
    id: uuid.UUID
    status: str
    target_query: str
    target_engine: str
    created_at: Optional[datetime] = None
    markdown_content: Optional[str] = None
    structured_recommendations: Optional[str] = None
    recommendations: List[Any] = []
    scan_id: Optional[uuid.UUID] = None
    competitor: Optional[Dict[str, Any]] = None
    cited_source: Optional[Dict[str, Any]] = None

class AgentAlertItem(BaseModel):
    id: str
    timestamp: str
    agent: str
    severity: str
    message: str

class DiscoveryInsightItem(BaseModel):
    id: str
    content: str
    created_at: datetime

class AgentsStatusResponse(BaseModel):
    brand_name: str
    automation_enabled: bool
    agents: List[Dict[str, Any]]
    discovery_insights: List[DiscoveryInsightItem]
    recent_alerts: List[AgentAlertItem]

class CreditTransaction(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    processed_payment_id: Optional[uuid.UUID] = None
    amount: int
    action_type: str
    description: Optional[str] = None
    reference_id: Optional[str] = None
    created_at: datetime

class CreditLedgerResponse(BaseModel):
    transactions: List[CreditTransaction]
    total: int
    limit: int
    offset: int

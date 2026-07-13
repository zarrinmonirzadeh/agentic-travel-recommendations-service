from typing import Literal
from pydantic import BaseModel, Field


Category = Literal[
    "hotel",
    "restaurant",
    "activity",
    "nightlife",
    "hostel",
    "casino",
]


class MemberProfile(BaseModel):
    member_id: str
    preferred_categories: list[Category]
    budget_level: Literal["budget", "midrange", "premium"]
    interests: list[str]


class PartnerConfig(BaseModel):
    partner_id: str
    recommendation_cap: int = Field(ge=1, le=20)
    excluded_categories: list[Category] = []
    promoted_categories: list[Category] = []


class RecommendationRequest(BaseModel):
    member_id: str
    partner_id: str
    destination: str = Field(min_length=2, max_length=80)
    limit: int = Field(default=5, ge=1, le=20)


class Recommendation(BaseModel):
    id: str
    name: str
    destination: str
    category: Category
    price_level: Literal["budget", "midrange", "premium"]
    score: float
    reason: str


class RecommendationResponse(BaseModel):
    member_id: str
    partner_id: str
    destination: str
    requested_limit: int
    enforced_limit: int
    excluded_categories: list[Category]
    recommendations: list[Recommendation]

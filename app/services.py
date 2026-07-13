from copy import deepcopy
from fastapi import HTTPException

from app.mock_data import MEMBERS, PARTNERS, CATALOG
from app.models import (
    MemberProfile,
    PartnerConfig,
    Recommendation,
    RecommendationRequest,
    RecommendationResponse,
)


def get_member_profile(member_id: str) -> MemberProfile:
    profile = MEMBERS.get(member_id)
    if not profile:
        raise HTTPException(status_code=404, detail=f"Unknown member_id: {member_id}")
    return profile


def get_partner_config(partner_id: str) -> PartnerConfig:
    config = PARTNERS.get(partner_id)
    if not config:
        raise HTTPException(status_code=404, detail=f"Unknown partner_id: {partner_id}")
    return config


def _budget_score(item_budget: str, member_budget: str) -> float:
    order = {"budget": 0, "midrange": 1, "premium": 2}
    distance = abs(order[item_budget] - order[member_budget])
    return {0: 2.0, 1: 1.0, 2: 0.0}[distance]


def generate_recommendations(
    request: RecommendationRequest,
) -> RecommendationResponse:
    member = get_member_profile(request.member_id)
    partner = get_partner_config(request.partner_id)

    candidates = []
    for raw in deepcopy(CATALOG):
        if raw["category"] in partner.excluded_categories:
            continue

        score = 1.0
        reasons = []

        if raw["category"] in member.preferred_categories:
            score += 3.0
            reasons.append("matches member category preferences")

        interest_matches = sorted(set(raw["tags"]) & set(member.interests))
        if interest_matches:
            score += 1.5 * len(interest_matches)
            reasons.append("matches interests: " + ", ".join(interest_matches))

        budget_points = _budget_score(raw["price_level"], member.budget_level)
        score += budget_points
        if budget_points == 2.0:
            reasons.append("matches preferred budget level")

        if raw["category"] in partner.promoted_categories:
            score += 0.75
            reasons.append("eligible under partner promotion policy")

        candidates.append(
            Recommendation(
                id=raw["id"],
                name=raw["name"],
                destination=request.destination,
                category=raw["category"],
                price_level=raw["price_level"],
                score=round(score, 2),
                reason="; ".join(reasons) or "general destination fit",
            )
        )

    candidates.sort(key=lambda item: (-item.score, item.name))

    enforced_limit = min(request.limit, partner.recommendation_cap)
    selected = candidates[:enforced_limit]

    return RecommendationResponse(
        member_id=request.member_id,
        partner_id=request.partner_id,
        destination=request.destination,
        requested_limit=request.limit,
        enforced_limit=enforced_limit,
        excluded_categories=partner.excluded_categories,
        recommendations=selected,
    )

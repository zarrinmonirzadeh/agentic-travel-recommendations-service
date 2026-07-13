from app.models import MemberProfile, PartnerConfig

MEMBERS = {
    "member-1001": MemberProfile(
        member_id="member-1001",
        preferred_categories=["hotel", "restaurant", "activity"],
        budget_level="premium",
        interests=["food", "culture", "hiking"],
    ),
    "member-1002": MemberProfile(
        member_id="member-1002",
        preferred_categories=["activity", "restaurant", "hotel"],
        budget_level="midrange",
        interests=["family", "museums", "parks"],
    ),
    "member-1003": MemberProfile(
        member_id="member-1003",
        preferred_categories=["hotel", "nightlife", "restaurant"],
        budget_level="budget",
        interests=["music", "social", "local food"],
    ),
}

PARTNERS = {
    "premium-bank": PartnerConfig(
        partner_id="premium-bank",
        recommendation_cap=5,
        excluded_categories=["hostel"],
        promoted_categories=["hotel", "restaurant"],
    ),
    "family-club": PartnerConfig(
        partner_id="family-club",
        recommendation_cap=4,
        excluded_categories=["nightlife", "casino"],
        promoted_categories=["activity"],
    ),
    "business-card": PartnerConfig(
        partner_id="business-card",
        recommendation_cap=3,
        excluded_categories=["hostel", "nightlife", "casino"],
        promoted_categories=["hotel", "restaurant"],
    ),
}

CATALOG = [
    {
        "id": "stay-1",
        "name": "Riverside Grand Hotel",
        "category": "hotel",
        "price_level": "premium",
        "tags": ["culture", "food", "business"],
    },
    {
        "id": "stay-2",
        "name": "Central Boutique Inn",
        "category": "hotel",
        "price_level": "midrange",
        "tags": ["culture", "local food"],
    },
    {
        "id": "stay-3",
        "name": "Backpacker's Hub",
        "category": "hostel",
        "price_level": "budget",
        "tags": ["social", "music"],
    },
    {
        "id": "food-1",
        "name": "Local Tasting Kitchen",
        "category": "restaurant",
        "price_level": "premium",
        "tags": ["food", "local food", "culture"],
    },
    {
        "id": "food-2",
        "name": "Market Street Café",
        "category": "restaurant",
        "price_level": "budget",
        "tags": ["local food", "family"],
    },
    {
        "id": "act-1",
        "name": "Guided City Culture Walk",
        "category": "activity",
        "price_level": "midrange",
        "tags": ["culture", "museums", "family"],
    },
    {
        "id": "act-2",
        "name": "Scenic Trail Adventure",
        "category": "activity",
        "price_level": "midrange",
        "tags": ["hiking", "parks", "family"],
    },
    {
        "id": "night-1",
        "name": "Downtown Live Music Lounge",
        "category": "nightlife",
        "price_level": "midrange",
        "tags": ["music", "social"],
    },
    {
        "id": "casino-1",
        "name": "Grand City Casino",
        "category": "casino",
        "price_level": "premium",
        "tags": ["nightlife", "social"],
    },
]

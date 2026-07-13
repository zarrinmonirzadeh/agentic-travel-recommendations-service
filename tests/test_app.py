from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_partner_cap_is_enforced():
    response = client.post(
        "/api/recommendations",
        json={
            "member_id": "member-1001",
            "partner_id": "business-card",
            "destination": "Portland",
            "limit": 10,
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["requested_limit"] == 10
    assert body["enforced_limit"] == 3
    assert len(body["recommendations"]) <= 3


def test_excluded_categories_are_removed():
    response = client.post(
        "/api/recommendations",
        json={
            "member_id": "member-1003",
            "partner_id": "family-club",
            "destination": "Seattle",
            "limit": 10,
        },
    )
    body = response.json()
    categories = {item["category"] for item in body["recommendations"]}
    assert "nightlife" not in categories
    assert "casino" not in categories


def test_mcp_tool_discovery():
    response = client.post(
        "/mcp",
        json={
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/list",
            "params": {},
        },
    )
    assert response.status_code == 200
    tools = response.json()["result"]["tools"]
    names = {tool["name"] for tool in tools}
    assert "get_recommendations" in names
    assert "get_member_profile" in names


def test_mcp_tool_invocation():
    response = client.post(
        "/mcp",
        json={
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/call",
            "params": {
                "name": "get_recommendations",
                "arguments": {
                    "member_id": "member-1001",
                    "partner_id": "premium-bank",
                    "destination": "Portland",
                    "limit": 10,
                },
            },
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["result"]["isError"] is False
    assert body["result"]["structuredContent"]["enforced_limit"] == 5

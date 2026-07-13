from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from app.models import RecommendationRequest, RecommendationResponse
from app.services import generate_recommendations, get_member_profile


app = FastAPI(
    title="Agentic Travel Recommendations Service",
    version="1.0.0",
    description="POC API with REST and MCP-compatible tool discovery/invocation.",
)

STATIC_DIR = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/recommendations", response_model=RecommendationResponse)
def recommendations(request: RecommendationRequest) -> RecommendationResponse:
    return generate_recommendations(request)


class JsonRpcRequest(BaseModel):
    jsonrpc: str = "2.0"
    id: int | str | None = None
    method: str
    params: dict[str, Any] = {}


TOOLS = [
    {
        "name": "get_recommendations",
        "description": (
            "Return personalized travel recommendations while enforcing "
            "partner-specific recommendation caps and category exclusions."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "member_id": {"type": "string"},
                "partner_id": {"type": "string"},
                "destination": {"type": "string"},
                "limit": {"type": "integer", "minimum": 1, "maximum": 20},
            },
            "required": ["member_id", "partner_id", "destination"],
        },
    },
    {
        "name": "get_member_profile",
        "description": "Return a mocked member profile for agent context.",
        "inputSchema": {
            "type": "object",
            "properties": {"member_id": {"type": "string"}},
            "required": ["member_id"],
        },
    },
]


def rpc_result(rpc_id: int | str | None, result: Any) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": rpc_id, "result": result}


def rpc_error(
    rpc_id: int | str | None,
    code: int,
    message: str,
    data: Any | None = None,
) -> dict[str, Any]:
    error: dict[str, Any] = {"code": code, "message": message}
    if data is not None:
        error["data"] = data
    return {"jsonrpc": "2.0", "id": rpc_id, "error": error}


@app.post("/mcp")
def mcp_endpoint(request: JsonRpcRequest) -> dict[str, Any]:
    if request.jsonrpc != "2.0":
        return rpc_error(request.id, -32600, "Invalid Request")

    if request.method == "initialize":
        return rpc_result(
            request.id,
            {
                "protocolVersion": "2024-11-05",
                "serverInfo": {
                    "name": "agentic-travel-recommendations",
                    "version": "1.0.0",
                },
                "capabilities": {"tools": {}},
            },
        )

    if request.method == "tools/list":
        return rpc_result(request.id, {"tools": TOOLS})

    if request.method == "tools/call":
        tool_name = request.params.get("name")
        arguments = request.params.get("arguments", {})

        try:
            if tool_name == "get_recommendations":
                parsed = RecommendationRequest(**arguments)
                result = generate_recommendations(parsed).model_dump()
            elif tool_name == "get_member_profile":
                member_id = arguments.get("member_id")
                if not member_id:
                    return rpc_error(
                        request.id,
                        -32602,
                        "member_id is required",
                    )
                result = get_member_profile(member_id).model_dump()
            else:
                return rpc_error(
                    request.id,
                    -32601,
                    f"Unknown tool: {tool_name}",
                )

            return rpc_result(
                request.id,
                {
                    "content": [
                        {
                            "type": "text",
                            "text": __import__("json").dumps(result, indent=2),
                        }
                    ],
                    "structuredContent": result,
                    "isError": False,
                },
            )
        except HTTPException as exc:
            return rpc_error(
                request.id,
                -32000,
                str(exc.detail),
                {"status_code": exc.status_code},
            )
        except Exception as exc:
            return rpc_error(request.id, -32602, "Invalid tool arguments", str(exc))

    return rpc_error(request.id, -32601, f"Unknown method: {request.method}")

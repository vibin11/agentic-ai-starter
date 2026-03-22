
from typing import Dict, Any


def validate_config_tool(payload: Dict[str, Any]) -> Dict[str, Any]:
    required_fields = ["account_id", "hostname", "version"]
    missing = [field for field in required_fields if field not in payload]

    return {
        "tool_name": "validate_config",
        "valid": len(missing) == 0,
        "missing_fields": missing,
        "summary": "Payload is valid" if not missing else "Payload is missing required fields",
    }


def summarize_request_tool(payload: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "tool_name": "summarize_request",
        "summary": f"Received request with keys: {list(payload.keys())}",
    }


TOOLS = {
    "validate_config": validate_config_tool,
    "summarize_request": summarize_request_tool,
}
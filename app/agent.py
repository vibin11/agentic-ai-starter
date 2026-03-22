
from typing import Any, Dict, List

from openai import AuthenticationError, OpenAI, RateLimitError
from app.config import OPENAI_API_KEY, OPENAI_MODEL
from app.tools import TOOLS


class AgentConfigurationError(Exception):
    pass


class AgentRuntimeError(Exception):
    pass


def get_client() -> OpenAI:
    if not OPENAI_API_KEY:
        raise AgentConfigurationError(
            "OPENAI_API_KEY is missing. Add a valid API key to your environment before calling /agent/run."
        )

    return OpenAI(api_key=OPENAI_API_KEY)


SYSTEM_PROMPT = """
You are an assistant that selects the best tool for the request.

Available tools:
1. validate_config: Use when the request asks to validate or check a config payload.
2. summarize_request: Use when the request asks for a summary of the payload or request.

Return only valid JSON in this format:
{
  "tool_name": "validate_config" | "summarize_request",
  "tool_input": { ... },
  "reason": "short explanation"
}
"""


def choose_tool(user_input: str, context: Dict[str, Any] | None = None) -> Dict[str, Any]:
    context = context or {}
    client = get_client()

    try:
        response = client.responses.create(
            model=OPENAI_MODEL,
            input=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": f"user_input: {user_input}\ncontext: {context}",
                },
            ],
        )
    except AuthenticationError as exc:
        raise AgentConfigurationError(
            "OpenAI rejected OPENAI_API_KEY. Update .env with a valid Platform API key and restart the server."
        ) from exc
    except RateLimitError as exc:
        raise AgentRuntimeError(
            "OpenAI quota is exhausted for this project. Add billing or increase quota, then retry /agent/run."
        ) from exc

    raw_text = response.output_text
    import json
    return json.loads(raw_text)


def run_agent(user_input: str, context: Dict[str, Any] | None = None) -> Dict[str, Any]:
    steps: List[str] = []
    steps.append("Received request")

    selection = choose_tool(user_input, context)
    tool_name = selection["tool_name"]
    tool_input = selection.get("tool_input", context or {})
    reason = selection.get("reason", "")

    steps.append(f"Model selected tool: {tool_name}")
    steps.append(f"Reason: {reason}")

    if tool_name not in TOOLS:
        return {
            "success": False,
            "user_input": user_input,
            "selected_tool": tool_name,
            "tool_result": None,
            "final_answer": f"Unknown tool selected: {tool_name}",
            "steps": steps,
        }

    tool_result = TOOLS[tool_name](tool_input)
    steps.append(f"Executed tool: {tool_name}")

    final_answer = f"Tool '{tool_name}' executed successfully. Result: {tool_result.get('summary', tool_result)}"

    return {
        "success": True,
        "user_input": user_input,
        "selected_tool": tool_name,
        "tool_result": tool_result,
        "final_answer": final_answer,
        "steps": steps,
    }

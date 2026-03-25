
from pydantic import BaseModel, Field
from typing import Any, Dict, List, Optional


class AgentRequest(BaseModel):
    user_input: str = Field(..., description="Natural language request from the user")
    context: Optional[Dict[str, Any]] = Field(default=None, description="Optional structured context")


class AgentResponse(BaseModel):
    success: bool
    user_input: str
    selected_tool: Optional[str] = None
    tool_result: Optional[Dict[str, Any]] = None
    final_answer: str
    steps: List[str] = Field(default_factory=list)


class DebugConfigResponse(BaseModel):
    app_env: str
    openai_model: str
    openai_api_key_present: bool
    openai_api_key_masked: Optional[str] = None

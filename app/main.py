
from fastapi import FastAPI, HTTPException

from app.agent import AgentConfigurationError, AgentRuntimeError, run_agent
from app.config import APP_ENV, OPENAI_API_KEY, OPENAI_MODEL
from app.schemas import AgentRequest, AgentResponse, DebugConfigResponse
from app.utils import mask_secret

app = FastAPI(title="Agentic AI Starter", version="0.1.0")


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/debug/config", response_model=DebugConfigResponse)
def debug_config() -> DebugConfigResponse:
    return DebugConfigResponse(
        app_env=APP_ENV,
        openai_model=OPENAI_MODEL,
        openai_api_key_present=bool(OPENAI_API_KEY),
        openai_api_key_masked=mask_secret(OPENAI_API_KEY) or None,
    )


@app.post("/agent/run", response_model=AgentResponse)
def run_agent_endpoint(request: AgentRequest) -> AgentResponse:
    try:
        result = run_agent(request.user_input, request.context)
    except AgentConfigurationError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except AgentRuntimeError as exc:
        raise HTTPException(status_code=429, detail=str(exc)) from exc

    return AgentResponse(**result)

"""Healthcheckroute (openinterface,non-acknowledged) -aggregate LLM Key / PostgreSQL / A2A State of theknowledgebase."""
import os

from fastapi import APIRouter
from sqlalchemy import text

from common import AI_OPENAI_API_KEY
from config import SessionLocal, config_manager
from core.a2a_client import a2a_rag_client
from core.response import failed, success

router = APIRouter()


@router.get("/health", summary="Healthscreening (open))")
async def health():
    checks = {

        "llm_api_key": bool(config_manager.get(AI_OPENAI_API_KEY) or os.getenv("ALIYUN_API_KEY")),
        "postgres": False,
        "a2a_rag": False,
    }
    try:
        with SessionLocal() as s:
            s.execute(text("SELECT 1"))
        checks["postgres"] = True
    except Exception:
        pass
    try:
        checks["a2a_rag"] = a2a_rag_client.health()
    except Exception:
        pass

    if all(checks.values()):
        return success(data=checks, msg="Everything isnormal.")
    return failed(data=checks, msg="Theresanabnormalcomponent.Check it out. checks Details")

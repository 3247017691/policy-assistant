"""Intentionalrecognition (routingsubsystem)): LLM Category V + tab tomap the node."""
from typing import Dict, List, Optional

from config import logger
from core.llm import chat

from .prompts import ROUTER_SYSTEM_PROMPT


ROUTE_MAPPING = {
    "knowledge": "knowledge_qa",
    "underwrite": "underwrite_slots",
    "recommend": "product_recommend",
    "insurance": "insurance_query",
    "chitchat": "chitchat",
}


def _history_to_text(history: Optional[List[Dict[str, str]]], max_turns: int = 12) -> str:
    """Historicaltranslation (mostrecent) 12 Article,ChineseRoleTag)."""
    if not history:
        return ""
    lines = ["[Historicaldialogue]"]
    for m in history[-max_turns:]:
        role = m.get("role", "user")
        label = {"assistant": "Assistant", "system": "System"}.get(role, "User")
        lines.append(f"{label}: {m.get('content', '')}")
    return "\n".join(lines) + "\n\n"


def classify(question: str, history: Optional[List[Dict[str, str]]]) -> str:
    """Intentrecognitionlargemodel + Thehistory of theworld, thebottom. knowledge."""
    if not question or not question.strip():
        return "knowledge"
    user_prompt = _history_to_text(history) + f"[Currentuserinput]{question}\nPleasereply toonlyonelabel inEnglish"
    try:
        content = chat([{"role": "system", "content": ROUTER_SYSTEM_PROMPT},
                        {"role": "user", "content": user_prompt}])
        r = (content or "").strip().lower()

        if "underwrite" in r or "Nuclearsecurity" in r:
            return "underwrite"

        if "insurance" in r or "Insurancepolicy" in r:
            return "insurance"
        if "recommend" in r or "Recommendations" in r:
            return "recommend"
        if "chitchat" in r or "- No, no, no." in r or "Universal" in r or "general" in r or "chat" in r:
            return "chitchat"
        return "knowledge"
    except Exception as e:
        logger.warning(f"[Route Nodes] Categoryfailed,retreat knowledge: {e}")
        return "knowledge"

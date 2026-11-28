"""LLM Unifiedseal (Aribacin) DashScope, OpenAI CompatibilityMode)."""
import json
import os
from typing import Any, Dict, Iterator, List, Optional

from langchain_core.messages import AIMessage, BaseMessage, ToolMessage
from langchain_openai import ChatOpenAI

from common import (AI_OPENAI_API_KEY, AI_OPENAI_BASE_URL, AI_OPENAI_MODEL,
                    AI_OPENAI_TEMPERATURE, AI_OPENAI_TIMEOUT)
from config import config_manager, logger


DEFAULT_BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"


def resolve_api_key() -> str:
    """KeyResolutionConfigurePlaceholder ${ALIYUN_API_KEY} → environmentvariablemissing isreportedaserror."""
    api_key = config_manager.get(AI_OPENAI_API_KEY) or os.getenv("ALIYUN_API_KEY")
    if not api_key:
        raise RuntimeError(
            "NoAlibrec API Key: Set up theenvironmentvariable ALIYUN_API_KEY"
            " (Copy .env.example Yes .env Fill in,ordirectlyset thesystemenvironmentvariable); "
            "Theprojectssecurityagreement is not a goodidea.Key Banhard-codedcode/Profile"
        )
    return api_key


def get_chat_model(temperature: Optional[float] = None, streaming: bool = False) -> ChatOpenAI:
    """Access ChatOpenAI Examples (DashScope CompatibilityMode); temperature=None Takes thedefault forconfiguration."""
    return ChatOpenAI(
        model=config_manager.get(AI_OPENAI_MODEL, "qwen3.8-flash"),
        base_url=config_manager.get(AI_OPENAI_BASE_URL, DEFAULT_BASE_URL),
        api_key=resolve_api_key(),
        temperature=config_manager.get(AI_OPENAI_TEMPERATURE, 0.8) if temperature is None else temperature,
        timeout=config_manager.get(AI_OPENAI_TIMEOUT, 30),
        streaming=streaming,
    )


def chat(messages: List[Dict[str, str]], temperature: Optional[float] = None) -> str:
    """Synchronisedialogue,return thefulltext."""
    model = get_chat_model(temperature=temperature)
    response = model.invoke(messages)
    return response.content


def stream(messages: List[Dict[str, str]], temperature: Optional[float] = None) -> Iterator[str]:
    """Fluentdialogue,paragraphbyparagraph yield textincrements."""
    model = get_chat_model(temperature=temperature, streaming=True)
    for chunk in model.stream(messages):
        content = chunk.content
        if content and isinstance(content, str):
            yield content




MAX_TOOL_ITERATIONS = 5  # Maximum ofmodelrepeatedrequest fortool


TOOL_LOOP_FALLBACK = " (Theservice istemporarilybusy andcannotgenerate acompleteresponse.Please retestorcontactmanualservicesat alaterstage.)"


def _normalize_tool_args(args: Any) -> Dict[str, Any]:
    """
    Thetoolinputgivenby theconsolidationmodelQwen Fluid Function Calling You canput thearrays in./Objectsequencedinto
    String ("durations": "[\"3Year\"]")leading toparameterverificationfailureyes [ { Start str
    Value json.loads, Parsing list/dict replaces theoriginaltype.
    """
    if not isinstance(args, dict):
        return {}
    normalized: Dict[str, Any] = {}
    for key, value in args.items():
        if isinstance(value, str):
            stripped = value.strip()
            if stripped[:1] in ("[", "{"):
                try:
                    parsed = json.loads(stripped)
                except Exception:
                    parsed = None
                if isinstance(parsed, (list, dict)):
                    normalized[key] = parsed
                    continue
        normalized[key] = value
    return normalized


def stream_with_tools(messages: List[Dict[str, str]], tools: List[Any],
                      temperature: Optional[float] = None,
                      max_iterations: int = MAX_TOOL_ITERATIONS) -> Iterator[str]:
    """
    Fluid Function Calling: PV token yield finaltexttools are notavailable from thetext on therotationalbasis
    When thesilenceexits yield Pocket-texttool-in-the-front _normalize_tool_args.
    """
    tool_map = {getattr(t, "name", None) or t.__name__: t for t in tools}
    model = get_chat_model(temperature=temperature, streaming=True).bind_tools(tools)
    current: List[BaseMessage] = list(messages)
    emitted = False
    for _ in range(max_iterations):
        tool_calls: List[dict] = []
        content_parts: List[str] = []
        for chunk in model.stream(current):
            if chunk.tool_call_chunks:

                if not tool_calls:
                    tool_calls = [{"name": "", "args": "", "id": ""}]
                last = tool_calls[-1]
                for piece in chunk.tool_call_chunks:
                    if piece.get("id"):
                        if last.get("id") and last["id"] != piece["id"]:
                            last = {"name": "", "args": "", "id": ""}
                            tool_calls.append(last)
                        last["id"] = piece["id"]
                    if piece.get("name"):
                        last["name"] += piece["name"]
                    if piece.get("args"):
                        last["args"] += piece["args"]
            elif chunk.content and isinstance(chunk.content, str):
                content_parts.append(chunk.content)
                emitted = True
                yield chunk.content
        if not tool_calls:
            if not emitted:
                logger.warning("[LLM] Fluenttoolcyclemodelreturnsemptycontentwithout atool to call for thebackgroundcase")
                yield TOOL_LOOP_FALLBACK
            return  # Finalroundtext to betaken from theprevioussession token Pass

        current.append(AIMessage(content="".join(content_parts),
                                 tool_calls=[{"name": tc["name"],
                                              "args": _normalize_tool_args(_safe_json(tc["args"])),
                                              "id": tc["id"]} for tc in tool_calls]))
        for tc in current[-1].tool_calls:
            tool = tool_map.get(tc["name"])
            try:
                content = str(tool.invoke(_normalize_tool_args(tc["args"]))) if tool else f"Tools {tc['name']} CannotinitialiseEvolutionsmailcomponent."
            except Exception as e:
                logger.error(f"[LLM] Tools {tc['name']} Implementationfailed{e}")
                content = f"Could notclosetemporaryfolder %s{e}"
            logger.info(f"[LLM] ToolCall {tc['name']} Done, back {len(content)} Character")

            current.append(ToolMessage(content=content, tool_call_id=tc["id"]))
    logger.warning(f"[LLM] ToolCallUp toMaximum {max_iterations} Do itagain,force it toend.")
    if not emitted:
        yield TOOL_LOOP_FALLBACK


def _safe_json(raw: Any) -> Dict[str, Any]:
    """Fluidaggregated tool args It could behalf-baked. JSON String,try to parsefailed toreturnempty dict."""
    if isinstance(raw, dict):
        return raw
    if not raw:
        return {}
    try:
        value = json.loads(raw)
        return value if isinstance(value, dict) else {}
    except Exception:
        logger.warning(f"[LLM] Toolinput referencingfailed,treatedbyempty referencing{str(raw)[:120]}")
        return {}

"""Multi-Intelligent SchedulingStatusDefinition + Expert Node + (b) Plots.

Ill see youat thetip. `prompts.py`, Imtrying toidentify him. `router.py`, See youat theexecutiveentrance. `orchestrator.py`.
"""
from typing import Any, Dict, Iterator, List, Optional

from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph
from typing_extensions import TypedDict

from config import config_manager, logger
from common.constants import HITL_ENABLED, HITL_MAX_ROUNDS
from core.llm import stream, stream_with_tools

from .advisor import advisor_service
from .insurance.tool import get_insurance_tools
from .prompts import (CHITCHAT_SYSTEM_PROMPT, INSURANCE_SYSTEM_PROMPT,
                      PRODUCT_RECOMMEND_SYSTEM_PROMPT)
from .recommend.tool import get_recommend_tools
from .router import ROUTE_MAPPING, classify
from .underwrite.service import underwrite_service
from .underwrite.slots import (ST_DISABLED, ST_NEED_CONFIRM, ST_READY,
                               apply_resume, build_hitl_payload, build_slots,
                               render_question)


class AdvisorState(TypedDict, total=False):
    question: str
    sessionId: Optional[str]
    userId: Optional[int]
    companyNo: Optional[str]

    userToken: Optional[str]

    applicantInfo: Optional[Dict[str, Any]]
    healthDeclaration: Optional[str]

    route: str
    agentResult: List[str]          # Expertoutputs token List (overpass, noconsumption))
    finalAnswer: str

    history: List[Dict[str, str]]

    underwriteSlots: Dict[str, Any]
    hitlRounds: int
    hitlPending: Optional[Dict[str, Any]]


def router_node(state: AdvisorState) -> Dict[str, Any]:
    """Route nodesLLM Intentionalclassification,writing. route."""
    route = classify(state.get("question", ""), state.get("history"))
    logger.info(f"[Route Nodes] Problem={state.get('question')}, Intention={route}, "
                f"History={len(state.get('history') or [])}")
    return {"route": route}


def route_dispatch(state: AdvisorState) -> str:
    """Conditionaldistributioncontains amatchingloop, and theanti-modelreturns to thevariant. END."""
    route = (state.get("route") or "knowledge").strip().lower()
    if "underwrite" in route:
        return "underwrite"
    if "insurance" in route:
        return "insurance"
    if "recommend" in route:
        return "recommend"
    if "chitchat" in route or "chat" in route or "general" in route:
        return "chitchat"
    return "knowledge"


def _emit(chunks: Iterator[str]) -> List[str]:
    """Consumerspecialistsflow and go token Writing LangGraph custom stream (Organization of theentrance SSE Passable)."""
    from langgraph.config import get_stream_writer
    writer = get_stream_writer()
    collected: List[str] = []
    for chunk in chunks:
        if chunk is None:
            continue
        collected.append(chunk)
        if writer is not None:
            writer(chunk)
    return collected


def knowledge_qa_node(state: AdvisorState) -> Dict[str, Any]:
    """Knowledge Questions andAnswersExpertA2A RemoteKnowledgeBank (policy_knowledge)Fluid,persist=False (UniqueLibrary forOuterLayer)."""
    logger.info(f"[Smart:Knowledgequestions andanswers] Requestreceived,session={state.get('sessionId')}")
    chunks = _emit(advisor_service.chat_stream(
        state.get("question", ""), state.get("sessionId"),
        state.get("userId"), state.get("companyNo"), persist=False))
    return {"agentResult": chunks}


def chitchat_node(state: AdvisorState) -> Dict[str, Any]:
    """
    GeneralDialogueExpertColdWar / Askquestions notrelated toinsurance,turn themodelstraight to thelargermodel (not to go to theknowledgebase)).

    Thereminderclearlyanswersonly toinsurance-relatedissues, and theotherquestionsrespectfullyrefuse to take back thesubject ofinsurance.
    """
    question = state.get("question", "")
    history = state.get("history") or []
    logger.info(f"[Smart:Generaldialogue] Receivedinput{question}")
    if not question or not question.strip():
        chunks = ["Im here. Whatinsurance-relatedissues do you need?"]
        _emit(iter(chunks))
        return {"agentResult": chunks}
    messages: List[Dict[str, str]] = [{"role": "system", "content": CHITCHAT_SYSTEM_PROMPT}]
    messages.extend(history)
    messages.append({"role": "user", "content": question})
    chunks = _emit(stream(messages))
    return {"agentResult": chunks}


def underwrite_slots_node(state: AdvisorState) -> Dict[str, Any]:
    """
    Nuclearsafetyslotcalculationidentification ofproduct → Check thescope of thecommunication. → Thetaboos arestill notmentioned.

    Threecases that dontstop. execute): 
      · Theuserdidnt mean thelist. → Handover to themodeltext.)
      · Theproduct is notconnected tosmartsafeguards. → Let themodel be atruenuclearsecurity.
      · HITL Switchoff / Structuredformportal (information isalreadycomplete))
    """
    if not bool(config_manager.get(HITL_ENABLED)):
        return {"underwriteSlots": {"status": ST_DISABLED}}


    if state.get("applicantInfo") and str(state.get("healthDeclaration") or "").strip():
        return {"underwriteSlots": {"status": ST_DISABLED}}

    question = state.get("question") or ""
    user_token = state.get("userToken") or ""
    slots = build_slots(question, user_token)
    logger.info(f"[Smart:Nuclearsecurity] Slot status={slots.get('status')} Products={slots.get('productName')} "
                f"Reference={len(slots.get('mentioned') or [])} To beconfirmed={len(slots.get('unmentioned') or [])}")
    return {"underwriteSlots": slots}


def underwrite_dispatch(state: AdvisorState) -> str:
    """Unenclosedconfirmation → Breakdirectimplementation ofsafeguards in therest of thecases."""
    slots = state.get("underwriteSlots") or {}
    if slots.get("status") != ST_NEED_CONFIRM:
        return "execute"
    rounds = int(state.get("hitlRounds") or 0)
    limit = int(config_manager.get(HITL_MAX_ROUNDS) or 1)
    if rounds >= limit:

        logger.warn(f"[Smart:Nuclearsecurity] Thenumber ofinterruptionsreached themaximum {limit}, Replace withtextquery")
        return "execute"
    return "ask"


def underwrite_ask_node(state: AdvisorState) -> Dict[str, Any]:
    """
    Interruptpointonlyfunctiononly interrupt + Result inmerger,none IO, Nosideeffects.

    """
    from langgraph.types import interrupt

    slots = state.get("underwriteSlots") or {}
    payload = build_hitl_payload(slots)
    answer = interrupt(payload)
    merged = apply_resume(slots, answer)
    logger.info(f"[Smart:Nuclearsecurity] Userconfirmed={merged.get('confirmed')} "
                f"- Youresure?={merged.get('excluded')}")
    return {"underwriteSlots": merged,
            "hitlRounds": int(state.get("hitlRounds") or 0) + 1}


def underwrite_execute_node(state: AdvisorState) -> Dict[str, Any]:
    """
    Nuclearprotectionimplementationstructuredparameters arepreferredchatscenesfollownaturallanguageflow.

    """
    question = state.get("question", "")
    applicant = state.get("applicantInfo")
    declaration = state.get("healthDeclaration")
    user_token = state.get("userToken") or ""
    slots = state.get("underwriteSlots") or {}

    if slots.get("status") == ST_READY:
        question = render_question(question, slots)

    if applicant and declaration and str(declaration).strip():
        logger.info(f"[Smart:SmartNuclearSecurity] Structuralrequest,insuredperson={applicant.get('name') if isinstance(applicant, dict) else applicant}")
        chunks = _emit(underwrite_service.smart_underwrite_stream(
            _to_applicant(applicant), declaration, user_token))
    else:
        logger.info(f"[Smart:SmartNuclearSecurity] Naturallanguagestreamentrance{question[:60]}")
        chunks = _emit(underwrite_service.smart_underwrite_from_text_stream(question, user_token))
    return {"agentResult": chunks}


def product_recommend_node(state: AdvisorState) -> Dict[str, Any]:
    """
    Product-recommendedexpertinternalrecommendedhint + LocalProduct QueryTool (Function Calling).

    Toolsby state.userToken Tie thecurrentloginuser,internal to thetool policyhub-insurance-app, 
    Guaranteedversusoperatingsystemtenants/Theuppershelfhas thesamecalibre themodelonlygets theresults of thequery, but its not. token.
    """
    question = state.get("question", "")
    history = state.get("history") or []
    user_token = state.get("userToken") or ""
    logger.info(f"[Smart:Productrecommendations] Thebloggersayshistory Number ofbars={len(history)}")
    if not question or not question.strip():
        chunks = ["Please tell me yourneeds forprotection, forexample,if you want toplace afamily with aseriousillness,budget foreachyear. 1 Can yourecommend it for me?"]
        _emit(iter(chunks))
        return {"agentResult": chunks}
    messages: List[Dict[str, str]] = [{"role": "system", "content": PRODUCT_RECOMMEND_SYSTEM_PROMPT}]
    messages.extend(history)
    messages.append({"role": "user", "content": question})
    chunks = _emit(stream_with_tools(messages, get_recommend_tools(user_token)))
    return {"agentResult": chunks}


def insurance_query_node(state: AdvisorState) -> Dict[str, Any]:
    """
    Insurancepolicy/Contractsearchspecialistinternalpolicyhousekeeper  shint + Twolocaltools (Function Calling).

        insurance_query -- Listperspective Whatpolicies do I have?/Orderfilter)
        contract_query  -- Documentaryperspectivecompletefile of theindividualcontractbycontractnumber

    Toolsby state.userToken Tiecurrentloginuser -- mypolicy/Contractdetailsinterfacereliesheavily onloginidentity
     (Serviceprovider user-token Revert UserVO → TakeIDnumbers andcheck yourdocumentsasaninsuredperson), 
    token Missing/Toolreturnsdirectly when it isdisabled"Re-entryrequired", Its not amistake."Noinsurancepolicy.".
    """
    question = state.get("question", "")
    history = state.get("history") or []
    user_token = state.get("userToken") or ""
    logger.info(f"[Smart:Insurancepolicyqueries] Advicereceived{question}, history Number ofbars={len(history)}")
    if not question or not question.strip():
        chunks = ["Please tell me what you want toask, forexamplecheck mypolicyorgive me thecontractnumber."]
        _emit(iter(chunks))
        return {"agentResult": chunks}
    messages: List[Dict[str, str]] = [{"role": "system", "content": INSURANCE_SYSTEM_PROMPT}]
    messages.extend(history)
    messages.append({"role": "user", "content": question})
    chunks = _emit(stream_with_tools(messages, get_insurance_tools(user_token)))
    return {"agentResult": chunks}


def summary_node(state: AdvisorState) -> Dict[str, Any]:
    """Summarized nodesovert, neverconsumed agentResult (Protection SSE -Run!)."""
    return {}


def _to_applicant(data: Any):
    """state - Yes. dict → ApplicantInfo (Thestructuralentrance tonuclearsecurity.)."""
    from pojo.dto import ApplicantInfo
    if isinstance(data, ApplicantInfo):
        return data
    if isinstance(data, dict):
        return ApplicantInfo(**{k: v for k, v in data.items()
                                if k in ApplicantInfo.model_fields})
    return ApplicantInfo()



def build_advisor_graph(
    checkpointer: Optional[BaseCheckpointSaver] = None,
) -> CompiledStateGraph:
    """
    Buildfiveexpertcharts (knowledge / underwrite / recommend / insurance / chitchat).

    Three ofthese arebrokendownunderwrite_slots (Count theslots, do it. IO Andset thewheel.)→ underwrite_ask
     (Only interrupt, Until theuserconfirms hishealth.)→ underwrite_execute (Turn thetool out theconclusion).
    Theotherfourexpertsremainsingle nodes.
    """
    graph = StateGraph(AdvisorState)
    graph.add_node("router", router_node)
    graph.add_node("knowledge_qa", knowledge_qa_node)

    graph.add_node("underwrite_slots", underwrite_slots_node)
    graph.add_node("underwrite_ask", underwrite_ask_node)
    graph.add_node("underwrite_execute", underwrite_execute_node)
    graph.add_node("product_recommend", product_recommend_node)
    graph.add_node("insurance_query", insurance_query_node)
    graph.add_node("chitchat", chitchat_node)
    graph.add_node("summary", summary_node)
    graph.add_edge(START, "router")
    graph.add_conditional_edges("router", route_dispatch, ROUTE_MAPPING)
    graph.add_conditional_edges("underwrite_slots", underwrite_dispatch,
                                {"ask": "underwrite_ask",
                                 "execute": "underwrite_execute"})
    graph.add_edge("underwrite_ask", "underwrite_execute")
    graph.add_edge("underwrite_execute", "summary")
    graph.add_edge("knowledge_qa", "summary")
    graph.add_edge("product_recommend", "summary")
    graph.add_edge("insurance_query", "summary")
    graph.add_edge("chitchat", "summary")
    graph.add_edge("summary", END)
    return graph.compile(checkpointer=checkpointer)

"""Organization of theimplementationentrancerun-off,faxspecialists token, Manyshipsfalldown,HITL Breaks back.

and `graph.py` Thedivision oflabour theresponsibility isover there."Whats thepicture like?" (Status + Nodes + Combination), 
This is theplace to takecare of."How do yourun thefigure?" (Step-driven,checkpointer, Suspend/Time torecover, todrop thevault).
"""
import asyncio
from typing import Any, AsyncIterator, Dict, List, Optional

from langgraph.graph.state import CompiledStateGraph
from langgraph.types import Command

from config import logger
from core.sse import NamedEvent

from .advisor_session import advisor_session_service
from .checkpoint import build_thread_id, get_checkpointer
from .graph import build_advisor_graph



_async_graphs: Dict[bool, CompiledStateGraph] = {}
_async_graph_lock: Optional[asyncio.Lock] = None


async def get_async_graph(with_checkpointer: bool = True) -> CompiledStateGraph:
    """
    Chart for thestepexecution (cache)).

    with_checkpointer=False Purpose Norequest session_id, I cant get it. thread_id, 
    - Yeah. checkpointer It isreporteddirectlywrong - it isdegraded to nostateat this time (originalbehavior)).
    """
    global _async_graph_lock
    if with_checkpointer in _async_graphs:
        return _async_graphs[with_checkpointer]
    if _async_graph_lock is None:
        _async_graph_lock = asyncio.Lock()
    async with _async_graph_lock:
        if with_checkpointer not in _async_graphs:
            cp = await get_checkpointer() if with_checkpointer else None
            _async_graphs[with_checkpointer] = build_advisor_graph(cp)
    return _async_graphs[with_checkpointer]


class AdvisorOrchestrator:
    """Multi-IntelligenceOrganizationEntryRunchart,PassageSpecialist token Streamsmultiple-wheelingreservoirs areunder thesameresponsibility of thefloor."""



    async def achat(self, question: str, session_id: Optional[str],
                    user_id, company_no: Optional[str],
                    user_token: Optional[str] = None) -> AsyncIterator[Any]:
        """
        Runcharts andflowoutputstoken Yes. str, Thestructuralbreakdown is... `NamedEvent("hitl", payload)`.

        Threekeypoints
        ① Lets go. `astream`, Sync nodeby LangGraph (a) Toexecute thelinearprocesswithoutblocking thecycle ofevents
        ② - Yeah. checkpointer + thread_id, Theonlyway to get it isby themap. `interrupt()` Hanging up,waiting resume Get it back.
        ③ Hanging**Not todrop thelibrary.** (Noansweryet,wait. resume Afullquestion andanswerperiod isprovidedafter theconclusion.
        """
        multi_turn = bool(session_id)
        user_key = f"{company_no or 'default'}:{user_id}"
        graph = await get_async_graph(with_checkpointer=multi_turn)
        config = self._config(multi_turn, company_no, user_id, session_id)



        pending = await self._pending_hitl(graph, config)
        if pending:
            logger.info(f"[Organization of theentrance] Session {session_id} There areunfinishedinterruptions and re-issuing{pending.get('slot')}")
            yield NamedEvent("hitl", self._with_session(pending, session_id))
            return

        history = (advisor_session_service.get_windowed_history(user_key, session_id)
                   if multi_turn else [])

        inputs: Dict[str, Any] = {
            "question": question,
            "sessionId": session_id,
            "userId": user_id,
            "companyNo": company_no,
            "userToken": user_token,
            "applicantInfo": None,       # ChatEntryConstant → NaturalLanguageExtracting
            "healthDeclaration": None,
            "history": history,

            "underwriteSlots": {},
            "hitlRounds": 0,
            "hitlPending": None,
        }

        answer_parts: List[str] = []
        try:
            async for chunk in graph.astream(inputs, stream_mode="custom", config=config):
                if isinstance(chunk, str):
                    answer_parts.append(chunk)
                    yield chunk
        except Exception as e:
            logger.error(f"[Organization of theentrance] Figureexecutionanomalies{e}")
            yield f" (Organizationanomaly{e})"
            return


        pending = await self._pending_hitl(graph, config)
        if pending:
            logger.info(f"[Organization of theentrance] Session {session_id} Hang up forconfirmation{pending.get('slot')}")
            yield NamedEvent("hitl", self._with_session(pending, session_id))
            return

        if multi_turn and answer_parts:
            advisor_session_service.append_turn(
                user_key, session_id, question, "".join(answer_parts))

    async def resume(self, session_id: str, user_id, company_no: Optional[str],
                     resolution: Dict[str, Any]) -> AsyncIterator[Any]:
        """
        Restoreinterrupted graphusefront-endconfirmationas `Command(resume=...)` Get back.

        `resolution` Reply fromFrontend slot Herestwotests
        ① thread Theremust beaninterruption and itdoes. 409, No, I dont."With ablank resume"Contaminatingstate); 
        ② slot Ithas to beconsistent with theone that washung.).
        """
        user_key = f"{company_no or 'default'}:{user_id}"
        if not session_id:
            yield NamedEvent("error", {"code": 409, "message": "Missing sessionId, Nodialogueresumed."})
            return

        graph = await get_async_graph(with_checkpointer=True)
        config = self._config(True, company_no, user_id, session_id)

        try:
            state = await graph.aget_state(config)
        except Exception as e:
            logger.error(f"[Organization of theentrance] Read checkpoint Failed{e}")
            yield NamedEvent("error", {"code": 500, "message": "Sessionstatusreadfailed,pleasestartagain"})
            return

        pending = self._extract_pending(state)
        if not pending:
            yield NamedEvent("error", {"code": 409,
                                       "message": "Noissuependingconfirmation ofcurrentsession (possiblysubmittedoroverdue))"})
            return
        if resolution.get("slot") and resolution["slot"] != pending.get("slot"):
            yield NamedEvent("error", {"code": 409, "message": "Pleaserefresh andtryagain toconfirm that theitemhaschanged"})
            return

        answer_parts: List[str] = []
        try:
            async for chunk in graph.astream(Command(resume=resolution),
                                             stream_mode="custom", config=config):
                if isinstance(chunk, str):
                    answer_parts.append(chunk)
                    yield chunk
        except Exception as e:
            logger.error(f"[Organization of theentrance] Revertexecutionanomaly{e}")
            yield f" (Restorefailed{e})"
            return


        pending = await self._pending_hitl(graph, config)
        if pending:
            yield NamedEvent("hitl", self._with_session(pending, session_id))
            return

        question = str((state.values or {}).get("question") or "")
        if answer_parts:
            advisor_session_service.append_turn(
                user_key, session_id, question, "".join(answer_parts))



    @staticmethod
    def _config(multi_turn: bool, company_no: Optional[str],
                user_id, session_id: Optional[str]) -> Dict[str, Any]:
        """- Yeah. checkpointer I have togive it to you. thread_id; Not asingleround. checkpoint Iwontgive it to youeither. config."""
        if not (multi_turn and session_id):
            return {}
        return {"configurable": {"thread_id": build_thread_id(company_no, user_id, session_id)}}

    @staticmethod
    def _extract_pending(state) -> Optional[Dict[str, Any]]:
        """From StateSnapshot . Thesuspendedload that you want tomount isremoved from thecontents."""
        interrupts = getattr(state, "interrupts", None) or ()
        if not interrupts:
            return None
        value = interrupts[0].value
        if isinstance(value, dict):
            return value
        return {"slot": "unknown", "message": str(value)}

    async def _pending_hitl(self, graph: CompiledStateGraph,
                            config: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        if not config:
            return None
        try:
            state = await graph.aget_state(config)
        except Exception as e:
            logger.warn(f"[Organization of theentrance] Could notclosetemporaryfolder %s{e}")
            return None
        return self._extract_pending(state)

    @staticmethod
    def _with_session(payload: Dict[str, Any], session_id: Optional[str]) -> Dict[str, Any]:
        """Interruptloadfilling sessionId: Frontend resume Welluse it tolocate them. thread."""
        data = dict(payload)
        data["sessionId"] = session_id
        return data



advisor_orchestrator = AdvisorOrchestrator()

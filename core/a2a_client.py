"""A2A Client -Call policy_knowledge Exposure toknowledgequestion andanswerintelligence (Client Role)."""
import asyncio
import queue
import threading
import time
import uuid
from typing import Iterator, List, Optional

import httpx
from a2a.client import A2ACardResolver, ClientConfig, ClientFactory
from a2a.types import (
    Message,
    Part,
    Role,
    TaskArtifactUpdateEvent,
    TaskState,
    TaskStatusUpdateEvent,
    TextPart,
)
from a2a.utils import get_artifact_text, get_message_text

from common import A2A_RAG_RETRY_INTERVAL, A2A_RAG_TIMEOUT, A2A_RAG_URL
from config import config_manager, logger


_DONE = object()


_CARD_TTL_SECONDS = 300.0


_CONNECT_TIMEOUT = 3.0


def _parts_text(parts: Optional[List[Part]]) -> str:
    """Part Spelltext inlist (non-text) Part Ignored, like FilePart/DataPart)."""
    if not parts:
        return ""
    return "".join(p.root.text for p in parts if isinstance(p.root, TextPart))


class A2ARagClient:
    """RAG Knowledgequestions andanswers A2A Client (save toloadsinglecases, see a2a_rag_client)."""

    def __init__(self):
        self._base_url = str(config_manager.get(A2A_RAG_URL, "http://127.0.0.1:8080")).rstrip("/")
        self._timeout = float(config_manager.get(A2A_RAG_TIMEOUT, 60))
        self._retry_interval = float(config_manager.get(A2A_RAG_RETRY_INTERVAL, 30))

        self._down_until = 0.0
        self._card = None
        self._card_at = 0.0

        self._loop: Optional[asyncio.AbstractEventLoop] = None
        self._thread: Optional[threading.Thread] = None
        self._loop_lock = threading.Lock()

    def _ensure_loop(self) -> asyncio.AbstractEventLoop:
        with self._loop_lock:
            if self._loop is None:
                self._loop = asyncio.new_event_loop()
                self._thread = threading.Thread(target=self._loop.run_forever,
                                                name="a2a-client-loop", daemon=True)
                self._thread.start()
        return self._loop

    def available(self) -> bool:
        """Currentavailabilitywindow (directrelease notavailableduringretreat))."""
        return time.time() >= self._down_until

    def _mark_down(self, reason: Exception) -> None:
        self._down_until = time.time() + self._retry_interval
        self._card = None
        logger.warning(f"[A2A] Knowledgebaseservices notavailable ({reason.__class__.__name__}: {reason}), "
                       f"{int(self._retry_interval)}s Nomoreinternalattemptscurrentcycle ofknowledgequestions andanswers isempty")

    def _mark_up(self) -> None:
        self._down_until = 0.0

    async def _get_card(self, http: httpx.AsyncClient):
        now = time.time()
        if self._card is not None and (now - self._card_at) < _CARD_TTL_SECONDS:
            return self._card
        card = await A2ACardResolver(http, self._base_url).get_agent_card()
        self._card = card
        self._card_at = now
        logger.info(f"[A2A] Knowledgebaseintelligencefound{card.name} ({card.url})")
        return card

    def ask_stream(self, question: str, session_id: Optional[str] = None) -> Iterator[str]:
        """
        Knowledgequestions andanswers (stream)).session_id As A2A context_id Overwhelming, theserviceendcontinues torotateaccordingly.

        Theserviceproviderreturns theemptyiterative (withoutexception) when it is notavailable, and the callerdetermines thedowngradingpolicy.
        """
        if not question or not question.strip():
            logger.warning("[A2A] Emptyproblem,skipknowledgebase call")
            return
        if not self.available():
            logger.debug("[A2A] Inanunusableretreatwindow, thisroundreturnsempty")
            return

        chunks: "queue.Queue" = queue.Queue()
        loop = self._ensure_loop()
        future = asyncio.run_coroutine_threadsafe(
            self._produce(question, session_id, chunks), loop)
        deadline = time.time() + self._timeout + 5

        try:
            while True:
                remain = deadline - time.time()
                if remain <= 0:
                    logger.warning(f"[A2A] Knowledgequestions andanswers aremorethan that. {int(self._timeout)}s Unfinished,interruptcurrentround")
                    future.cancel()
                    break
                try:
                    item = chunks.get(timeout=min(remain, 1.0))
                except queue.Empty:
                    continue
                if item is _DONE:
                    break
                if isinstance(item, BaseException):
                    self._mark_down(item)
                    break
                yield item
        finally:

            try:
                future.result(timeout=0.1)
            except Exception:
                pass

    def ask(self, question: str, session_id: Optional[str] = None) -> str:
        """Knowledgequestions andanswers (syncwhole). Theserviceendreturnsemptystrings when it is notavailable."""
        return "".join(self.ask_stream(question, session_id))

    async def _produce(self, question: str, session_id: Optional[str],
                       chunks: "queue.Queue") -> None:
        """Run! A2A Fluidsession,inserttextincrementsintoqueueabnormalentry (subordinationbyconsumptionside))."""
        try:
            timeout = httpx.Timeout(self._timeout, connect=_CONNECT_TIMEOUT)


            async with httpx.AsyncClient(timeout=timeout, trust_env=False) as http:
                card = await self._get_card(http)
                client = ClientFactory(ClientConfig(streaming=True,
                                                    httpx_client=http)).create(card)
                message = Message(
                    message_id=uuid.uuid4().hex,
                    role=Role.user,
                    parts=[Part(root=TextPart(text=question))],
                    context_id=session_id or None,
                )
                emitted = False
                async for event in client.send_message(message):
                    text = self._event_text(event, allow_task_text=not emitted)
                    if text:
                        emitted = True
                        chunks.put(text)
                self._mark_up()
                if not emitted:
                    logger.warning(f"[A2A] Knowledgebasedoes notreturncontent{question[:40]}")
        except Exception as e:
            chunks.put(e)
        finally:
            chunks.put(_DONE)

    @staticmethod
    def _event_text(event, allow_task_text: bool = False) -> str:
        """Drawstextincrements fromclientevents. (TaskArtifactUpdateEvent)It isanincrementalblock initself (avoidingduplication with theincrementalblocks that havebeenissued).)"""
        if isinstance(event, Message):
            return get_message_text(event)
        if isinstance(event, tuple) and len(event) == 2:
            task, update = event
            if isinstance(update, TaskArtifactUpdateEvent):
                return get_artifact_text(update.artifact)
            if isinstance(update, TaskStatusUpdateEvent):
                if update.status.state in (TaskState.failed, TaskState.rejected,
                                           TaskState.canceled):
                    logger.warning(f"[A2A] Termexpires{update.status.state}")
                return ""
            if allow_task_text and task is not None:
                return "".join(get_artifact_text(a) for a in (task.artifacts or []))
            return ""
        return ""

    def health(self, timeout: float = 3.0) -> bool:
        """Detectionservice isonline (healthcheckroute,failureonlyreturns) False)."""
        if not self.available():
            return False
        try:
            loop = self._ensure_loop()
            future = asyncio.run_coroutine_threadsafe(self._probe(timeout), loop)
            return bool(future.result(timeout=timeout + 1))
        except Exception as e:
            logger.debug(f"[A2A] Healthcheckfailed{e}")
            return False

    async def _probe(self, timeout: float) -> bool:
        try:
            async with httpx.AsyncClient(timeout=httpx.Timeout(timeout),
                                         trust_env=False) as http:
                await self._get_card(http)
            return True
        except Exception:
            self._card = None
            return False


a2a_rag_client = A2ARagClient()

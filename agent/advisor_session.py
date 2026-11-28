"""Consultantsessionservice,storage PostgreSQL."""
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Optional

from sqlalchemy import delete, func, select, text

from common import AI_ADVISOR_MAX_MESSAGES, AI_ADVISOR_TTL_SECONDS
from config import config_manager
from config.DB import Base, engine
from dao.BaseDAO import BaseDAO
from pojo.entity import AdvisorHistory, AdvisorSession


def build_user_key(company_no: Optional[str], user_id) -> str:
    """userKey = company_no:user_id."""
    return f"{company_no if company_no is not None else 'default'}:{user_id}"


def _now_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")


class AdvisorSessionService(BaseDAO):
    """Consultantsessionindex andservices."""

    def __init__(self):
        self._ttl = int(config_manager.get(AI_ADVISOR_TTL_SECONDS, 604800))
        self._max_messages = int(config_manager.get(AI_ADVISOR_MAX_MESSAGES, 20))
        Base.metadata.create_all(engine)


    def create_session(self, user_key: str) -> str:
        """NewSession,Back sessionId."""
        session_id = uuid.uuid4().hex
        now = datetime.now()

        def _op(s):
            self._purge_expired(s, user_key, now)
            s.add(AdvisorSession(session_id=session_id, user_key=user_key,
                                 title="NewDialogue", message_count=0,
                                 created_at=now, updated_at=now))

        self._execute(_op)
        return session_id

    def list_sessions(self, user_key: str) -> List[dict]:
        """Lists allcurrentusersessions."""
        def _op(s):
            rows = s.scalars(
                select(AdvisorSession)
                .where(AdvisorSession.user_key == user_key)
                .order_by(AdvisorSession.updated_at.desc())).all()
            return [self._summary(r) for r in rows]

        return self._execute(_op)

    def get_session_history(self, user_key: str, session_id: str) -> List[dict]:
        """Question andanswerfull for asession (frontendecho) / Illtalk to youlater.)."""
        def _op(s):
            rows = s.scalars(
                select(AdvisorHistory)
                .where(AdvisorHistory.user_key == user_key,
                       AdvisorHistory.session_id == session_id)
                .order_by(AdvisorHistory.id)).all()
            return [{"role": r.role, "content": r.content,
                     "timestamp": r.created_at.isoformat(timespec="seconds")}
                    for r in rows]

        return self._execute(_op)

    def delete_session(self, user_key: str, session_id: str) -> None:
        """DeleteSession (Summary) + History + Figurestates arecleanedtogether)."""
        thread_id = f"{user_key}:{session_id}"

        def _op(s):
            s.execute(delete(AdvisorHistory).where(
                AdvisorHistory.user_key == user_key,
                AdvisorHistory.session_id == session_id))
            s.execute(delete(AdvisorSession).where(
                AdvisorSession.user_key == user_key,
                AdvisorSession.session_id == session_id))
            _purge_checkpoints(s, [thread_id])

        self._execute(_op)

    def get_windowed_history(self, user_key: str, session_id: str,
                             override_max: int = 0) -> List[Dict[str, str]]:
        """Recent N History,turn [{"role","content"}] (Hey,model,slidewindow.)."""
        if not session_id:
            return []
        max_n = override_max if override_max > 0 else self._max_messages

        def _op(s):
            rows = s.scalars(
                select(AdvisorHistory)
                .where(AdvisorHistory.user_key == user_key,
                       AdvisorHistory.session_id == session_id)
                .order_by(AdvisorHistory.id.desc())
                .limit(max_n)).all()
            return [{"role": r.role, "content": r.content} for r in reversed(rows)]

        return self._execute(_op)

    def append_turn(self, user_key: str, session_id: str,
                    user_question: str, ai_answer: str) -> None:
        """
        Questions andanswersduring thisround areclosedwritten inhistory + Updates thesummary ofsessions.
        Before thefirstround ofproblems 15 CharactergenerationtitlesmessageCount +2.
        """
        now = datetime.now()

        def _op(s):
            is_first = s.scalar(
                select(func.count()).select_from(AdvisorHistory).where(
                    AdvisorHistory.user_key == user_key,
                    AdvisorHistory.session_id == session_id)) == 0
            s.add_all([
                AdvisorHistory(session_id=session_id, user_key=user_key,
                               role="user", content=user_question, created_at=now),
                AdvisorHistory(session_id=session_id, user_key=user_key,
                               role="assistant", content=ai_answer, created_at=now),
            ])
            session = s.scalar(select(AdvisorSession).where(
                AdvisorSession.user_key == user_key,
                AdvisorSession.session_id == session_id))
            if session is not None:
                if is_first and user_question:
                    session.title = (user_question[:15] + "...") if len(user_question) > 15 else user_question
                session.updated_at = now
                session.message_count += 2

        self._execute(_op)

    @staticmethod
    def _summary(row: AdvisorSession) -> dict:
        return {"sessionId": row.session_id, "title": row.title,
                "createdAt": row.created_at.isoformat(timespec="seconds"),
                "updatedAt": row.updated_at.isoformat(timespec="seconds"),
                "messageCount": row.message_count}

    def _purge_expired(self, s, user_key: str, now: datetime) -> None:
        """Inertity TTL: Clear theuser TTL . Theprevioussession anditshistory,chartstatus."""
        cutoff = now - timedelta(seconds=self._ttl)
        stale = s.scalars(select(AdvisorSession.session_id).where(
            AdvisorSession.user_key == user_key,
            AdvisorSession.updated_at < cutoff)).all()
        if not stale:
            return
        s.execute(delete(AdvisorHistory).where(
            AdvisorHistory.user_key == user_key,
            AdvisorHistory.session_id.in_(stale)))
        s.execute(delete(AdvisorSession).where(
            AdvisorSession.user_key == user_key,
            AdvisorSession.session_id.in_(stale)))
        _purge_checkpoints(s, [f"{user_key}:{sid}" for sid in stale])


def _purge_checkpoints(s, thread_ids: List[str]) -> None:
    """
    Remove thechartstatus ofthesesessions (HITL InterruptHanging checkpoints Go, go, go!).

    thread_id and user_key:session_id Consistency (see checkpoint.build_thread_id), 
    So itspossible toclean uptogetherover theconversationlifecycle,without thereversechartstate.

    checkpointer Thesetables dontexist when theyreclosed.
    UndefinedTable Call back (session)/Historysdeletion willfail.).
    """
    if not thread_ids:
        return
    try:
        exists = s.execute(text("select to_regclass('public.checkpoints')")).scalar()
    except Exception:
        return
    if not exists:
        return
    for tid in thread_ids:
        for table in ("checkpoint_writes", "checkpoint_blobs", "checkpoints"):
            try:
                s.execute(text(f"delete from {table} where thread_id = :tid"), {"tid": tid})
            except Exception:

                continue


advisor_session_service = AdvisorSessionService()

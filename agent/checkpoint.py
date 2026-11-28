"""Enduring theFigure (LangGraph checkpointer).

HITL Thehardpremise`interrupt()` Drop theexecutionpad.`Command(resume=...)` Get back.
No, Im not. checkpointer You just have touse thehint to get themodel toitself."Remember what youasked in thelastround.", Thatssoft.

Twoconstraints thatmust beknown

1. **Ithas to beused. AsyncPostgresSaver**.Sync `PostgresSaver` Its... `aget_tuple/aput`
   Directly in thebasecategory `raise NotImplementedError`, And thelayoutentrancegoes. `astream` (Steppath).
2. **Windows Itmust be. SelectorEventLoop**.psycopg The steptconnects to asyncio Default
   ProactorEventLoop Its not amistake. Its amistake.**Quietly.**Until theconnectpool isover-- itseasy totrace.
   Miscalculation"PG I cant get it in there.".main.py Slicedbeforestartup policy.
"""
import asyncio
import sys
from typing import Any, Dict, Optional

from langgraph.checkpoint.base import BaseCheckpointSaver

from common.constants import (CHECKPOINT_DSN, CHECKPOINT_ENABLED,
                              CHECKPOINT_POOL_SIZE, DB_URL)
from config import config_manager, logger

_saver: Optional[BaseCheckpointSaver] = None
_pool: Any = None
_lock: Optional[asyncio.Lock] = None


def checkpoint_enabled() -> bool:
    """Configureswitches (turnoffor back to no-statemap,act inline withoriginal)."""
    return bool(config_manager.get(CHECKPOINT_ENABLED))


def _dsn() -> str:
    """
    checkpoint Its for you. psycopg Native DSN.

    ConfigureLeaveFreeFrom db.url Pumpkin. -- db.url Yes. SQLAlchemy Format
    `postgresql+psycopg://...`, psycopg We have toremove thedrivers suffix. `+psycopg`.
    So thepassword isonlyone-spaced and itdoesntdrift.
    """
    explicit = str(config_manager.get(CHECKPOINT_DSN) or "").strip()
    if explicit:
        return explicit
    return str(config_manager.get(DB_URL)).replace("+psycopg", "")


def build_thread_id(company_no: Optional[str], user_id: Any, session_id: str) -> str:
    """
    Session → checkpoint Threadidentification.

    - Yeah. company_no + user_id Prefix is**Secureborders**: PressOnly session_id If youspell,
    Differentusersguess thesame session_id Thegovernmenthasbeenable torestore thestate ofinterruption.
    """
    return f"{company_no if company_no is not None else 'default'}:{user_id}:{session_id}"


async def get_checkpointer() -> Optional[BaseCheckpointSaver]:
    """
    InertInitialization checkpointer (First call to thepool. + ),laterreuse.

    Initializationfailed**Downgrade MemorySaver** Instead ofdropping out of theway thedisruptioncapacity isstill ineffect (theprocess isalive)), 
    Its just a reboot thatslost.Betterthan thewholeconversation.
    """
    global _saver, _pool, _lock

    if not checkpoint_enabled():
        return None
    if _saver is not None:
        return _saver

    if _lock is None:
        _lock = asyncio.Lock()
    async with _lock:
        if _saver is not None:
            return _saver

        try:
            from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
            from psycopg_pool import AsyncConnectionPool

            dsn = _dsn()
            _pool = AsyncConnectionPool(
                conninfo=dsn,
                min_size=1,
                max_size=int(config_manager.get(CHECKPOINT_POOL_SIZE) or 5),
                open=False,

                kwargs={"autocommit": True, "prepare_threshold": 0},
            )
            await _pool.open(wait=True, timeout=15)
            _saver = AsyncPostgresSaver(_pool)
            await _saver.setup()
            logger.info(f"[checkpoint] PostgresSaver Ready (Customs)={_mask(dsn)})")
        except Exception as e:
            logger.error(f"[checkpoint] Postgres Initializationfailed,downgraded MemorySaver (Disruptionafterrestarting will belost.): {e}")
            from langgraph.checkpoint.memory import MemorySaver
            if _pool is not None:
                try:
                    await _pool.close()
                except Exception:
                    pass
                _pool = None
            _saver = MemorySaver()

        return _saver


async def close_checkpointer() -> None:
    """Releaseconnectpool whenprocessexits (uvicorn Closehook call)."""
    global _pool, _saver, _lock
    if _pool is not None:
        try:
            await _pool.close()
        except Exception as e:
            logger.warn(f"[checkpoint] Connectionpooloffabnormal{e}")
    _pool = None
    _saver = None
    _lock = None


def _mask(dsn: str) -> str:
    """Theloggoes to thepassword."""
    try:
        head, tail = dsn.split("://", 1)
        creds, rest = tail.split("@", 1)
        user = creds.split(":", 1)[0]
        return f"{head}://{user}:***@{rest}"
    except Exception:
        return "<dsn>"

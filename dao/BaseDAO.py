from contextlib import contextmanager
from typing import Callable, Generator, TypeVar

from sqlalchemy.orm import scoped_session

from config import SessionLocal, logger

T = TypeVar('T')  # Broadtype for _execute Thereturnvaluetypehint of themethod

class BaseDAO:
    """All DAO ."""

    @contextmanager
    def _session_scope(self) -> Generator[scoped_session, None, None]:
        """Databasesessioncontextmanager. (Finalclosure) session, Avoid aleak inconnection)"""
        session = SessionLocal()  # FromGlobal Session Plantacquisition session
        try:
            yield session  # Exposure with Statement
            session.commit()  # Submitservicesafternormalsessionimplementation
        except Exception as e:
            session.rollback()  # Unusualrollbacksencountered
            logger.exception("Databaseserviceexecutionfailed,rolling back.Errordetails%s", e)
            raise  # Keepthrowing out theanomaly foroutsidedisposal.
        finally:
            session.close()  # CloseSessions,ReleaseConnectingResources

    def _execute(self, func: Callable[[scoped_session], T]) -> T:
        """Harmonizedatabaseoperations andcaptureanomalies."""
        try:

            with self._session_scope() as session:
                return func(session)
        except Exception as e:

            logger.exception("Databaseoperationfailed%s", e)
            raise  # Theanomalycontinues to bethrown out, andcalls aremade.

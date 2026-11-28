"""web Routebag."""
from .chat import router as chat_router
from .session import router as session_router
from .underwrite import router as underwrite_router
from .demo import router as demo_router
from .health import router as health_router

__all__ = [
    "chat_router", "session_router", "underwrite_router",
    "demo_router", "health_router",
]

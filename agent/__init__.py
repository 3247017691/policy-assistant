"""
Agent Registrationform -- WebApp Unified onstartup init(), Unified onclose destroy().
"""
from typing import Dict

from .base import BaseAgent


AGENTS: Dict[str, BaseAgent] = {}


def register_agent(agent: BaseAgent) -> BaseAgent:
    """Registration Agent (Duplicateregistration of thesamename will beoverwritten)."""
    AGENTS[agent.name] = agent
    return agent


async def init_agents() -> None:
    """Initialize allregistered Agent (WebApp startup Call)."""
    for agent in AGENTS.values():
        await agent.init()


async def destroy_agents() -> None:
    """Destroy allregistered Agent (WebApp shutdown Call)."""
    for agent in AGENTS.values():
        await agent.destroy()


__all__ = ["AGENTS", "register_agent", "init_agents", "destroy_agents", "BaseAgent"]

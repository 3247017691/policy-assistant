"""
Agent Basecategory.

init()/destroy() Lifecycleby WebApp startup/shutdown (a)Unifieddriver
Experts Agent Succession to thiscategory register_agent() In AGENTS Registrationform.
"""


class BaseAgent:
    """SmartBodyBaseCategory.Subclassneedssettings name (Registrationform key)."""

    name: str = "base"
    description: str = ""

    async def init(self) -> None:
        """Starthooksbuildconnections, preheatresources,etc. (WebApp startup Call)."""

    async def destroy(self) -> None:
        """Close thehookfree theresources (WebApp shutdown Call)."""

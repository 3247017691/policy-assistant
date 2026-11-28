"""SmartNuclearSecurity -ServiceLevel.

Keeponlyflowlinksexternal HTTP Peer (/ai/underwrite/smart/stream)WithSmart Scheduling
 (underwrite_execute_node)Allflow,sync DTO Theentrance is on theway. call_with_tools Together.
"""
from typing import Iterator, Optional

from config import logger
from core.llm import stream_with_tools
from pojo.dto import ApplicantInfo

from ..prompts import UNDERWRITE_SYSTEM_PROMPT
from .tool import get_underwrite_tools


class UnderwriteService:
    """SmartNuclearProtectionServices."""



    def smart_underwrite_stream(self, applicant: ApplicantInfo,
                                health_declaration: Optional[str],
                                user_token: str = "") -> Iterator[str]:
        """StructuredNuclearSecurity (Flow))."""
        return self._stream_underwrite(applicant, health_declaration, user_token)



    def smart_underwrite_from_text_stream(self, free_text: str,
                                          user_token: str = "") -> Iterator[str]:
        """Naturallanguageprotection (stream)informationadequacyjudgement isentirely in thehands of thehint + Thetoolitself."""
        logger.info(f"[SmartNuclearSecurity] FluentNaturalLanguageEntry,OriginalText{free_text}")
        return self._stream_with_tools(free_text, user_token)



    def _stream_underwrite(self, applicant: ApplicantInfo,
                           health_declaration: Optional[str],
                           user_token: str = "") -> Iterator[str]:
        return self._stream_with_tools(
            self.build_question(applicant, health_declaration), user_token)

    def _stream_with_tools(self, question: str, user_token: str = "") -> Iterator[str]:
        yield from stream_with_tools(
            [{"role": "system", "content": UNDERWRITE_SYSTEM_PROMPT},
             {"role": "user", "content": question}],
            get_underwrite_tools(user_token),
        )

    @staticmethod
    def build_question(applicant: ApplicantInfo,
                       health_declaration: Optional[str]) -> str:
        """Use thestructuredforminformationas anaturallanguagequery."""
        return ("Information on theinsuredperson" + json_like(applicant)
                + "\nHealthinformation" + (health_declaration or ""))


def json_like(applicant: ApplicantInfo) -> str:
    """Thepolicyholderinformation issequencedinto acompactstring."""
    parts = [f"name={applicant.name}", f"age={applicant.age}",
             f"gender={applicant.gender}", f"income={applicant.income}",
             f"city={applicant.city}"]
    return "ApplicantInfo(" + ", ".join(parts) + ")"



underwrite_service = UnderwriteService()

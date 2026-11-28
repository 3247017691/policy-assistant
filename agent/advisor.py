"""AI Insuranceconsultant (A2A RemoteKnowledgeBank + PostgreSQL Multiplerounds). (avoidingfrontend「EmptyReply」This is amindlessphenomenon)"""
from typing import Iterator, List, Optional

from config import logger
from core.a2a_client import a2a_rag_client

from .advisor_session import advisor_session_service, build_user_key


A2A_UNAVAILABLE_NOTICE = ("Knowledge Questions andAnswerssmartbody notavailable for the timebeingKnowledgeBankService (policy_knowledge)Nostartorconnectionfailed,"
                          "Pleasetryagainlater. Thesmartnuclearprogram,productreferral,etc. are notaffected.")


class AdvisorService:
    """AI Insuranceconsultant (knowledgequestion andanswer) A2A)."""

    def chat_stream(self, question: str, session_id: Optional[str],
                    user_id, company_no: Optional[str],
                    persist: bool = True) -> Iterator[str]:
        """
        SSE Fluid theanswer to theknowledgebase token Passageknowledgebasedoes notuse tosend abackgroundhint.
        persist=False Timeonly toconsume andflowundefeated (multi-intellectuallayers areintegrated)).
        """
        logger.info(f"[AIConsultants] FluentChat (A2A), User={user_id}, Session={session_id}, "
                    f"Question{question}, persist={persist}")
        multi_turn = bool(session_id)
        user_key = build_user_key(company_no, user_id)

        answer_parts: List[str] = []
        for chunk in a2a_rag_client.ask_stream(question, session_id):
            answer_parts.append(chunk)
            yield chunk


        if not answer_parts:
            logger.warning("[AIConsultants] Knowledgebase did notreturncontent (A2A Servicemay not bestarted) ,Downward Hint")
            yield A2A_UNAVAILABLE_NOTICE
            return


        if multi_turn and persist:
            advisor_session_service.append_turn(user_key, session_id, question,
                                                "".join(answer_parts))



advisor_service = AdvisorService()

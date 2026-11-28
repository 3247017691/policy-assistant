"""Smartnuclearroute. (/ai/underwrite Prefix)"""
from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse

from agent.underwrite.service import underwrite_service
from core.auth import LoginUser, get_login_user, get_user_token
from core.sse import sse_stream

router = APIRouter()


@router.get("/smart/stream", summary="SmartNuclearProtection (NaturalLanguage Fluent))")
async def smart_underwrite_stream(question: str = Query(..., description="Naturallanguageprotectiondescription"),
                                  user: LoginUser = Depends(get_login_user),
                                  userToken: str = Depends(get_user_token)):
    """
    Naturallanguageflownuclearsafeguardslargemodelsextractdiseaseinformationautonomously → RuledEngineTool → Theconclusions andrecommendations are astreamingoutput.
    Original user-token Passover to theruleenginetool forgatewayawareness.
    """
    chunks = underwrite_service.smart_underwrite_from_text_stream(question, userToken)
    return StreamingResponse(sse_stream(chunks), media_type="text/event-stream")

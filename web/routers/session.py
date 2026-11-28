"""Consultantsessionroute.Path. (/ai/advisor Prefix)"""
from fastapi import APIRouter, Depends

from agent.advisor_session import advisor_session_service, build_user_key
from core.auth import LoginUser, get_login_user
from core.response import success

router = APIRouter()


@router.post("/session", summary="Creates aconsultantsession")
async def create_session(user: LoginUser = Depends(get_login_user)):
    """Create anewsession,return sessionId."""
    session_id = advisor_session_service.create_session(
        build_user_key(user.company_no, user.id))
    return success(session_id, user=user)


@router.get("/sessions", summary="SessionList")
async def list_sessions(user: LoginUser = Depends(get_login_user)):
    """Lists thesummary of theconsultantsession of thecurrentloginuser (indescendingorder ofupdate))."""
    sessions = advisor_session_service.list_sessions(
        build_user_key(user.company_no, user.id))
    return success(sessions, user=user)


@router.get("/session/{session_id}", summary="Sessionhistory")
async def get_session(session_id: str, user: LoginUser = Depends(get_login_user)):
    """Drawfullquestion andanswerrecords forspecifiedsessions (frontendechoes) / Illtalk to youlater.)."""
    history = advisor_session_service.get_session_history(
        build_user_key(user.company_no, user.id), session_id)
    return success(history, user=user)


@router.delete("/session/{session_id}", summary="RemoveSession")
async def delete_session(session_id: str, user: LoginUser = Depends(get_login_user)):
    """Deletespecifiedsession anditshistory (summary) + Historycleans up.)."""
    advisor_session_service.delete_session(
        build_user_key(user.company_no, user.id), session_id)
    return success(True, user=user)

"""AI Consultants...chattingroute. (/ai/advisor Prefix)"""
from fastapi import APIRouter, Body, Depends, Query
from fastapi.responses import StreamingResponse

from agent.orchestrator import advisor_orchestrator
from core.auth import LoginUser, get_login_user, get_user_token
from core.sse import sse_stream_async

router = APIRouter()


@router.get("/chat/multi/stream", summary="SSEFluidchats,multi-intelligenceorganization")
async def chat_multi_stream(question: str = Query(..., description="Userproblems"),
                            sessionId: str = Query(None, description="SessionID (Optional)"),
                            source: str = Query(None, description="Callsourceschat=H5 Assistant,allow. HITL Interactive"),
                            user: LoginUser = Depends(get_login_user),
                            userToken: str = Depends(get_user_token)):
    """
    Multi-Intelligent FlowRouter Intentionalroute → One of thefiveexperts (knowledgequestions andanswers)/Nuclearsecurity/Product QueryRecommendations/Insurancepolicyqueries/Generaldialogue)
    → Summary Passagehistoryinjectedbymap (glidewindow) 20), Align theentranceafter theflow. appendTurn Drop thelibrary.

    - Yeah. sessionId Enable checkpointer (thread_id = Company:User:Themeeting washeld in themorning.
    Its goingdown. `event: hitl` Structuredbreakby `POST /chat/multi/resume` Pick it up.
    sessionId Decline toemptyassingle-wheel no-statemap (no) thread_id I cantrecover theinterruption.).

    Original user-token It isdistributedtogether fortransmission toproduct-recommendedtools and to thepolicyquerytool policyhub-insurance-app
     (Revert thetenantcontext thepolicysearchalsorelies on it toobtain thecurrentcustomerIDnumber).
    """
    chunks = advisor_orchestrator.achat(question, sessionId, user.id,
                                        user.company_no, userToken)
    return StreamingResponse(sse_stream_async(chunks), media_type="text/event-stream")


@router.post("/chat/multi/resume", summary="Restoreby HITL Interrupteddialogue")
async def chat_multi_resume(payload: dict = Body(...,
                              description="sessionId + slot + Confirmresults (refer tofrontendasoriginal))"),
                            user: LoginUser = Depends(get_login_user),
                            userToken: str = Depends(get_user_token)):
    """
    Returning theconfirmedfront-end to theinterruptedimage (Command(resume=...)), Follow-up token Go on. SSE -Down.

    Acceptonly**Its adeadend.**Session No toconfirmdirect 409, Avoiding theempty resume Contaminatedstate.
    """
    session_id = (payload or {}).get("sessionId")
    chunks = advisor_orchestrator.resume(session_id, user.id, user.company_no,
                                         payload or {})
    return StreamingResponse(sse_stream_async(chunks), media_type="text/event-stream")

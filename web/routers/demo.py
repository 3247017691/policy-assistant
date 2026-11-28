"""AI Connectivitytestroute. (/ai/demo Prefix)"""
from fastapi import APIRouter, Query
from fastapi.responses import StreamingResponse

from core.llm import chat, stream
from core.response import success
from core.sse import sse_stream

router = APIRouter()


@router.get("/hello", summary="AIConnectivitytesting")
async def hello(message: str = Query("Hello.Pleaseintroduceyourself.")):
    """Simple call tovalidatemodelconnections (nohinttemplate))."""
    result = chat([{"role": "system", "content": "Youre afriendlyman.AIAssistant,pleaseanswerbriefly."},
                   {"role": "user", "content": message}])
    return success(result)


@router.get("/stream", summary="AIFluidTest")
async def demo_stream(message: str = Query("Threesentences todescribe therole ofinsurance.")):
    """Streamoutputvalidation."""
    chunks = stream([{"role": "system", "content": "You are ageneralassistant ininsurancescience, soanswer inplainlanguage."},
                     {"role": "user", "content": message}])
    return StreamingResponse(sse_stream(chunks), media_type="text/event-stream")

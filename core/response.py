"""Unifiedresponseshell (withfrontendagreed) {code, msg, data, operationTime} Structure)."""
from datetime import datetime, timedelta, timezone
from typing import Any, Optional

CN_TZ = timezone(timedelta(hours=8))


TEACHING_TIP = "Allinterfacesat thissite areusedonly forteachingpresentations, and alldata are notreal and are notused forotherpurposes!"


def _now_str() -> str:
    """CurrentTime (GMT+8), Format yyyy-MM-dd HH:mm:ss."""
    return datetime.now(CN_TZ).strftime("%Y-%m-%d %H:%M:%S")


def build(code: int, msg: str, data: Any = None) -> dict:
    """Thesimplestresponse (nologinuserscene))."""
    return {"code": code, "msg": msg, "data": data, "operationTime": _now_str()}


def _with_operator(resp: dict, user: Any) -> dict:
    """Supplementoperatorinformation whenlogin isavailable + (c) Astatement ofteaching."""
    if user is not None:
        resp["operatorId"] = getattr(user, "id", None)
        resp["operatorName"] = getattr(user, "real_name", None)
        resp["tip"] = TEACHING_TIP
    return resp


def success(data: Any = None, msg: str = "Operation completed", user: Any = None) -> dict:
    """Successfulresponse."""
    return _with_operator(build(200, msg, data), user)


def failed(data: Any = None, msg: str = "System isrunningabnormally.", code: int = 1503, user: Any = None) -> dict:
    """Failedresponse."""
    return _with_operator(build(code, msg, data), user)


def validate_error(data: Any = None, msg: str = "Parameterverificationanomaly", user: Any = None) -> dict:
    """Parameterverificationfailed."""
    return _with_operator(build(1505, msg, data), user)


def reserved(data: Any = None, msg: str = "Interface preset,functionally re-engineered andopen") -> dict:
    """
    Uniquereply for presetinterfaceHTTP 200 + Businesscode 501.
    Withbusinesscodeinstead of HTTP 501, Its for thefrontend./Gateway"Notachieved"and"Serviceabnormal."Distinct.
    """
    return build(501, msg, data)

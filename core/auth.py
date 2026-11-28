"""user-token Secular -byvirtue of 32 bit jti Cha. Redis Revertloginuser (the) jti No, its not. JWT, Signingfailed, thepractice isabandoned)."""
import json
from dataclasses import dataclass
from typing import Optional

import redis as redis_lib
from fastapi import HTTPException, Request

from common import AUTH_USER_TOKEN_HEADER, AUTH_USER_TOKEN_KEY_PREFIX
from config import config_manager, logger, redis_client


@dataclass
class LoginUser:
    """Loginuserkeyfields (Redis Cacheed in JSON Structure)."""

    id: Optional[int] = None
    real_name: str = ""
    company_no: str = ""
    username: str = ""
    mobile: str = ""
    only_authenticate: bool = False


def _parse_id(value) -> Optional[int]:
    """Redisson JsonJacksonCodec Thedefaulttypemechanism will be Long SequenceAs
    ["java.lang.Long", "1371..."] (Redis Theactualstorage of the graphs in the graphs) and theexactnumbers./Strings intwoforms."""
    if isinstance(value, list) and value:
        value = value[-1]
    if value is None or value == "":
        return None
    return int(value)


def resolve_user_by_token(token: str) -> Optional[LoginUser]:
    """Yeah. user-token (jti)Cha. Redis Switch UserVO; Returndoes notexistorhasexpired None."""
    prefix = config_manager.get(AUTH_USER_TOKEN_KEY_PREFIX, "oauth:user-token:")
    raw = redis_client.get(f"{prefix}{token}")
    if not raw:
        return None
    try:
        data = json.loads(raw)
    except (TypeError, ValueError):
        logger.error(f"[Auth] user-token Cachecontentresolutionfailed{raw[:120]!r}")
        return None
    return LoginUser(
        id=_parse_id(data.get("id")),
        real_name=data.get("realName") or "",
        company_no=data.get("companyNo") or "",
        username=data.get("username") or "",
        mobile=data.get("mobile") or "",
        only_authenticate=bool(data.get("onlyAuthenticate")),
    )


def _extract_token(request: Request) -> str:
    """Original fromRequest user-token (jti): Priority user-token, Compatibility Authorization: Bearer."""
    header_name = config_manager.get(AUTH_USER_TOKEN_HEADER, "user-token")
    token = request.headers.get(header_name)
    if not token:

        auth = request.headers.get("Authorization", "")
        if auth.lower().startswith("bearer "):
            token = auth[7:].strip()
    return token or ""


def get_user_token(request: Request) -> str:
    """FastAPI DependencyTakingraw user-token (jti), Fordownstreamservices."""
    return _extract_token(request)


def get_login_user(request: Request) -> LoginUser:
    """FastAPI DependencyFrom user-token Head (compatible) Authorization: Bearer)Parsingloginusers."""
    token = _extract_token(request)
    if not token:
        raise HTTPException(status_code=401, detail="Pleaselog in anduse it.AIServices")

    try:
        user = resolve_user_by_token(token)
    except redis_lib.RedisError as e:
        logger.error(f"[Auth] Redis OtherOrganiser{e}")
        raise HTTPException(status_code=503, detail="Theaccreditationservice is notavailable for the timebeing.Pleasetryagainlater")
    if user is None:
        raise HTTPException(status_code=401, detail="Loginexpired,please re-enter")
    return user

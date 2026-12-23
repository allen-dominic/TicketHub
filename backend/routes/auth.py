import logging
import os
from typing import Any
from uuid import UUID

import httpx
from fastapi import APIRouter, HTTPException
from fastapi.concurrency import run_in_threadpool
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import exc as sqlalchemy_exc
from sqlalchemy.dialects.postgresql import insert

from ..db.database import SessionLocal
from ..db.models import Profile

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["auth"])


class SignupRequest(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    email: str = Field(min_length=3, max_length=320)
    password: str = Field(min_length=6)

    @field_validator("name", "email")
    @classmethod
    def strip_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("This field must not be blank.")
        return value


class LoginRequest(BaseModel):
    email: str = Field(min_length=3, max_length=320)
    password: str = Field(min_length=1)

    @field_validator("email")
    @classmethod
    def strip_email(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Email must not be blank.")
        return value


def _supabase_config() -> tuple[str, str]:
    url = os.getenv("SUPABASE_URL") or os.getenv("VITE_SUPABASE_URL")
    api_key = (
        os.getenv("SUPABASE_PUBLISHABLE_KEY")
        or os.getenv("SUPABASE_ANON_KEY")
        or os.getenv("VITE_SUPABASE_PUBLISHABLE_KEY")
    )
    if not url or not api_key:
        logger.error("Supabase URL and publishable key must be configured")
        raise HTTPException(
            status_code=500,
            detail="Supabase authentication is not configured on the server.",
        )

    base_url = url.rstrip("/")
    if base_url.endswith("/rest/v1"):
        base_url = base_url[:-len("/rest/v1")]
    return base_url, api_key


async def _supabase_auth_request(
    path: str, payload: dict[str, Any]
) -> dict[str, Any]:
    base_url, api_key = _supabase_config()
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(
                f"{base_url}/auth/v1/{path}",
                headers={"apikey": api_key},
                json=payload,
            )
    except httpx.RequestError as error:
        logger.warning("Supabase Auth request failed: %s", error)
        raise HTTPException(
            status_code=502,
            detail="Could not reach Supabase authentication.",
        ) from error

    try:
        result = response.json()
    except ValueError as error:
        logger.error("Supabase Auth returned a non-JSON response")
        raise HTTPException(
            status_code=502,
            detail="Supabase authentication returned an invalid response.",
        ) from error

    if not isinstance(result, dict):
        raise HTTPException(
            status_code=502,
            detail="Supabase authentication returned an invalid response.",
        )
    if not response.is_success:
        detail = (
            result.get("msg")
            or result.get("message")
            or result.get("error_description")
            or result.get("error")
            or "Supabase authentication failed."
        )
        raise HTTPException(status_code=response.status_code, detail=str(detail))
    return result


def _ensure_profile(user: dict[str, Any], full_name: str) -> None:
    user_id = user.get("id")
    if not isinstance(user_id, str):
        raise HTTPException(
            status_code=502,
            detail="Supabase created an account without a user ID.",
        )

    try:
        profile_id = UUID(user_id)
    except ValueError as error:
        raise HTTPException(
            status_code=502,
            detail="Supabase returned an invalid user ID.",
        ) from error

    try:
        with SessionLocal() as db:
            statement = (
                insert(Profile)
                .values(id=profile_id, full_name=full_name)
                .on_conflict_do_update(
                    index_elements=[Profile.id],
                    set_={"full_name": full_name},
                )
            )
            db.execute(statement)
            db.commit()
    except sqlalchemy_exc.SQLAlchemyError as error:
        logger.exception("Could not save profile for new Supabase user")
        raise HTTPException(
            status_code=500,
            detail="The account was created, but its profile could not be saved.",
        ) from error


@router.post("/signup")
async def signup(request: SignupRequest) -> dict[str, Any]:
    result = await _supabase_auth_request(
        "signup",
        {
            "email": request.email,
            "password": request.password,
            "data": {"full_name": request.name},
        },
    )
    user = result.get("user")
    if user is None and isinstance(result.get("id"), str):
        user = result
        result = {**result, "user": user}
    if isinstance(user, dict) and user.get("id"):
        await run_in_threadpool(_ensure_profile, user, request.name)
    return result


@router.post("/login")
async def login(request: LoginRequest) -> dict[str, Any]:
    return await _supabase_auth_request(
        "token?grant_type=password",
        {"email": request.email, "password": request.password},
    )

from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_shared_cards(
    request: Request,
    db: Session,
):

    query = db.query(models.SharedCards)

    shared_cards_all = query.all()
    shared_cards_all = (
        [new_data.to_dict() for new_data in shared_cards_all]
        if shared_cards_all
        else shared_cards_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shared_cards_all": shared_cards_all},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """qKrqCQSHASUwMhg38UO6QEaTGwPf05LjK6_RjvgjTJA="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """qKrqCQSHASUwMhg38UO6QEaTGwPf05LjK6_RjvgjTJA="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def get_roast_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.RoastSessions)

    roast_sessions_all = query.all()
    roast_sessions_all = (
        [new_data.to_dict() for new_data in roast_sessions_all]
        if roast_sessions_all
        else roast_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"roast_sessions_all": roast_sessions_all},
    }
    return res


async def get_roast_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RoastSessions)
    query = query.filter(and_(models.RoastSessions.id == id))

    roast_sessions_one = query.first()

    roast_sessions_one = (
        (
            roast_sessions_one.to_dict()
            if hasattr(roast_sessions_one, "to_dict")
            else vars(roast_sessions_one)
        )
        if roast_sessions_one
        else roast_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"roast_sessions_one": roast_sessions_one},
    }
    return res


async def post_roast_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostRoastSessions,
):
    user_id: Union[int, float] = raw_data.user_id
    image_url: str = raw_data.image_url
    image_thumbnail_url: str = raw_data.image_thumbnail_url
    selected_tone: str = raw_data.selected_tone
    ai_analysis_raw: str = raw_data.ai_analysis_raw
    roast_text: str = raw_data.roast_text
    fix_it_tips: str = raw_data.fix_it_tips
    color_palette: str = raw_data.color_palette
    room_style_detected: str = raw_data.room_style_detected
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "image_url": image_url,
        "roast_text": roast_text,
        "fix_it_tips": fix_it_tips,
        "color_palette": color_palette,
        "created_at_dt": created_at_dt,
        "selected_tone": selected_tone,
        "ai_analysis_raw": ai_analysis_raw,
        "image_thumbnail_url": image_thumbnail_url,
        "room_style_detected": room_style_detected,
    }
    new_roast_sessions = models.RoastSessions(**record_to_be_added)
    db.add(new_roast_sessions)
    db.commit()
    db.refresh(new_roast_sessions)
    roast_sessions_inserted_record = new_roast_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"roast_sessions_inserted_record": roast_sessions_inserted_record},
    }
    return res


async def put_roast_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRoastSessionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    image_url: str = raw_data.image_url
    image_thumbnail_url: str = raw_data.image_thumbnail_url
    selected_tone: str = raw_data.selected_tone
    ai_analysis_raw: str = raw_data.ai_analysis_raw
    roast_text: str = raw_data.roast_text
    fix_it_tips: str = raw_data.fix_it_tips
    color_palette: str = raw_data.color_palette
    room_style_detected: str = raw_data.room_style_detected
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.RoastSessions)
    query = query.filter(and_(models.RoastSessions.id == id))
    roast_sessions_edited_record = query.first()

    if roast_sessions_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "image_url": image_url,
            "roast_text": roast_text,
            "fix_it_tips": fix_it_tips,
            "color_palette": color_palette,
            "created_at_dt": created_at_dt,
            "selected_tone": selected_tone,
            "ai_analysis_raw": ai_analysis_raw,
            "image_thumbnail_url": image_thumbnail_url,
            "room_style_detected": room_style_detected,
        }.items():
            setattr(roast_sessions_edited_record, key, value)

        db.commit()

        db.refresh(roast_sessions_edited_record)

        roast_sessions_edited_record = (
            roast_sessions_edited_record.to_dict()
            if hasattr(roast_sessions_edited_record, "to_dict")
            else vars(roast_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"roast_sessions_edited_record": roast_sessions_edited_record},
    }
    return res


async def get_tone_variants(
    request: Request,
    db: Session,
):

    query = db.query(models.ToneVariants)

    tone_variants_all = query.all()
    tone_variants_all = (
        [new_data.to_dict() for new_data in tone_variants_all]
        if tone_variants_all
        else tone_variants_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tone_variants_all": tone_variants_all},
    }
    return res


async def get_tone_variants_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ToneVariants)
    query = query.filter(and_(models.ToneVariants.id == id))

    tone_variants_one = query.first()

    tone_variants_one = (
        (
            tone_variants_one.to_dict()
            if hasattr(tone_variants_one, "to_dict")
            else vars(tone_variants_one)
        )
        if tone_variants_one
        else tone_variants_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tone_variants_one": tone_variants_one},
    }
    return res


async def post_tone_variants(
    request: Request,
    db: Session,
    raw_data: schemas.PostToneVariants,
):
    roast_session_id: Union[int, float] = raw_data.roast_session_id
    tone: str = raw_data.tone
    roast_text: str = raw_data.roast_text
    generated_at_dt: str = convert_to_datetime(raw_data.generated_at_dt)

    record_to_be_added = {
        "tone": tone,
        "roast_text": roast_text,
        "generated_at_dt": generated_at_dt,
        "roast_session_id": roast_session_id,
    }
    new_tone_variants = models.ToneVariants(**record_to_be_added)
    db.add(new_tone_variants)
    db.commit()
    db.refresh(new_tone_variants)
    tone_variants_inserted_record = new_tone_variants.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tone_variants_inserted_record": tone_variants_inserted_record},
    }
    return res


async def put_tone_variants_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutToneVariantsId,
):
    id: str = raw_data.id
    roast_session_id: Union[int, float] = raw_data.roast_session_id
    tone: str = raw_data.tone
    roast_text: str = raw_data.roast_text
    generated_at_dt: str = convert_to_datetime(raw_data.generated_at_dt)

    query = db.query(models.ToneVariants)
    query = query.filter(and_(models.ToneVariants.id == id))
    tone_variants_edited_record = query.first()

    if tone_variants_edited_record:
        for key, value in {
            "id": id,
            "tone": tone,
            "roast_text": roast_text,
            "generated_at_dt": generated_at_dt,
            "roast_session_id": roast_session_id,
        }.items():
            setattr(tone_variants_edited_record, key, value)

        db.commit()

        db.refresh(tone_variants_edited_record)

        tone_variants_edited_record = (
            tone_variants_edited_record.to_dict()
            if hasattr(tone_variants_edited_record, "to_dict")
            else vars(tone_variants_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tone_variants_edited_record": tone_variants_edited_record},
    }
    return res


async def delete_tone_variants_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ToneVariants)
    query = query.filter(and_(models.ToneVariants.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        tone_variants_deleted = record_to_delete.to_dict()
    else:
        tone_variants_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tone_variants_deleted": tone_variants_deleted},
    }
    return res


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    avatar_url: str = raw_data.avatar_url
    auth_provider: str = raw_data.auth_provider
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "avatar_url": avatar_url,
        "display_name": display_name,
        "auth_provider": auth_provider,
        "created_at_dt": created_at_dt,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    avatar_url: str = raw_data.avatar_url
    auth_provider: str = raw_data.auth_provider
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "avatar_url": avatar_url,
            "display_name": display_name,
            "auth_provider": auth_provider,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def get_shared_cards_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SharedCards)
    query = query.filter(and_(models.SharedCards.id == id))

    shared_cards_one = query.first()

    shared_cards_one = (
        (
            shared_cards_one.to_dict()
            if hasattr(shared_cards_one, "to_dict")
            else vars(shared_cards_one)
        )
        if shared_cards_one
        else shared_cards_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shared_cards_one": shared_cards_one},
    }
    return res


async def post_shared_cards(
    request: Request,
    db: Session,
    raw_data: schemas.PostSharedCards,
):
    roast_session_id: Union[int, float] = raw_data.roast_session_id
    card_image_url: str = raw_data.card_image_url
    share_token: str = raw_data.share_token
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "share_token": share_token,
        "created_at_dt": created_at_dt,
        "card_image_url": card_image_url,
        "roast_session_id": roast_session_id,
    }
    new_shared_cards = models.SharedCards(**record_to_be_added)
    db.add(new_shared_cards)
    db.commit()
    db.refresh(new_shared_cards)
    shared_cards_inserted_record = new_shared_cards.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shared_cards_inserted_record": shared_cards_inserted_record},
    }
    return res


async def put_shared_cards_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSharedCardsId,
):
    id: str = raw_data.id
    roast_session_id: Union[int, float] = raw_data.roast_session_id
    card_image_url: str = raw_data.card_image_url
    share_token: str = raw_data.share_token
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SharedCards)
    query = query.filter(and_(models.SharedCards.id == id))
    shared_cards_edited_record = query.first()

    if shared_cards_edited_record:
        for key, value in {
            "id": id,
            "share_token": share_token,
            "created_at_dt": created_at_dt,
            "card_image_url": card_image_url,
            "roast_session_id": roast_session_id,
        }.items():
            setattr(shared_cards_edited_record, key, value)

        db.commit()

        db.refresh(shared_cards_edited_record)

        shared_cards_edited_record = (
            shared_cards_edited_record.to_dict()
            if hasattr(shared_cards_edited_record, "to_dict")
            else vars(shared_cards_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shared_cards_edited_record": shared_cards_edited_record},
    }
    return res


async def delete_shared_cards_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SharedCards)
    query = query.filter(and_(models.SharedCards.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        shared_cards_deleted = record_to_delete.to_dict()
    else:
        shared_cards_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shared_cards_deleted": shared_cards_deleted},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def delete_roast_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RoastSessions)
    query = query.filter(and_(models.RoastSessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        roast_sessions_deleted = record_to_delete.to_dict()
    else:
        roast_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"roast_sessions_deleted": roast_sessions_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJhcHVydmEuc21yaXRpKzA5ODc2NTQzMjEyMzQ1Njc4OTA4NzY1NDc2NTQzMjM0NTZAbWF5c29uLmRldiIsICJ1c2VyX2lkIjogIjMwMjE3ZjRiM2JmYzQ5Y2ViMGNiOWNhMjlhMjQ0YzFkIiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMTMiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIjMwMjE3ZjRiM2JmYzQ5Y2ViMGNiOWNhMjlhMjQ0YzFkIiwgInNpZ251cF9xdWVzdGlvbiI6IDMsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzgyMTM0ODIyLCAiZXhwaXJ5X3RpbWUiOiAxNzgyMTM0ODIyfSqyELpTrdSCggiFVPEp-Qc2OxcqewxI0eeTqbkCXml0BDW5zMjOqO4sI9v2zRvQqpmC0n1cmeQdp-K-Y76GLgw",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://api.beemerbenzbentley.site/sigma/api/v1/sso/auth/google/login?collection_id=coll_ce188b3b57a74868a78f9357247059a1",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """qKrqCQSHASUwMhg38UO6QEaTGwPf05LjK6_RjvgjTJA=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def get_testinggggggggggggggggggggggggggggggggggggggggggggggggggggggggggg(
    request: Request,
    db: Session,
):
    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {},
    }
    return res

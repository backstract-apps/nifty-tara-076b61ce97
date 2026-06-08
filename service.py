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


async def get_media_play_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.MediaPlayLogs)

    media_play_logs_all = query.all()
    media_play_logs_all = (
        [new_data.to_dict() for new_data in media_play_logs_all]
        if media_play_logs_all
        else media_play_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"media_play_logs_all": media_play_logs_all},
    }
    return res


async def get_admin_moderation_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.AdminModerationLogs)

    admin_moderation_logs_all = query.all()
    admin_moderation_logs_all = (
        [new_data.to_dict() for new_data in admin_moderation_logs_all]
        if admin_moderation_logs_all
        else admin_moderation_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_moderation_logs_all": admin_moderation_logs_all},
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

    secret_key = """ebjq4SkQq5GMgpCpWzpGcyOtWSB_RnMvFVzugDcGdEw="""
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


async def get_categories(
    request: Request,
    db: Session,
):

    query = db.query(models.Categories)

    categories_all = query.all()
    categories_all = (
        [new_data.to_dict() for new_data in categories_all]
        if categories_all
        else categories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_all": categories_all},
    }
    return res


async def get_playlist_media(
    request: Request,
    db: Session,
):

    query = db.query(models.PlaylistMedia)

    playlist_media_all = query.all()
    playlist_media_all = (
        [new_data.to_dict() for new_data in playlist_media_all]
        if playlist_media_all
        else playlist_media_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"playlist_media_all": playlist_media_all},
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

    secret_key = """ebjq4SkQq5GMgpCpWzpGcyOtWSB_RnMvFVzugDcGdEw="""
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


async def get_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProfiles)

    user_profiles_all = query.all()
    user_profiles_all = (
        [new_data.to_dict() for new_data in user_profiles_all]
        if user_profiles_all
        else user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_all": user_profiles_all},
    }
    return res


async def get_playlists(
    request: Request,
    db: Session,
):

    query = db.query(models.Playlists)

    playlists_all = query.all()
    playlists_all = (
        [new_data.to_dict() for new_data in playlists_all]
        if playlists_all
        else playlists_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"playlists_all": playlists_all},
    }
    return res


async def get_playlists_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Playlists)
    query = query.filter(and_(models.Playlists.id == id))

    playlists_one = query.first()

    playlists_one = (
        (
            playlists_one.to_dict()
            if hasattr(playlists_one, "to_dict")
            else vars(playlists_one)
        )
        if playlists_one
        else playlists_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"playlists_one": playlists_one},
    }
    return res


async def get_media(
    request: Request,
    db: Session,
):

    query = db.query(models.Media)

    media_all = query.all()
    media_all = (
        [new_data.to_dict() for new_data in media_all] if media_all else media_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"media_all": media_all},
    }
    return res


async def get_media_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Media)
    query = query.filter(and_(models.Media.id == id))

    media_one = query.first()

    media_one = (
        (media_one.to_dict() if hasattr(media_one, "to_dict") else vars(media_one))
        if media_one
        else media_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"media_one": media_one},
    }
    return res


async def post_media(
    request: Request,
    db: Session,
    raw_data: schemas.PostMedia,
):
    uploaded_by: Union[int, float] = raw_data.uploaded_by
    title: str = raw_data.title
    description: str = raw_data.description
    file_url: str = raw_data.file_url
    thumbnail_url: str = raw_data.thumbnail_url
    media_type: str = raw_data.media_type
    category: str = raw_data.category
    language: str = raw_data.language
    artist_name: str = raw_data.artist_name
    duration_seconds: Union[int, float] = raw_data.duration_seconds
    play_count: Union[int, float] = raw_data.play_count
    status: str = raw_data.status
    is_featured: Union[int, float] = raw_data.is_featured
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "status": status,
        "category": category,
        "file_url": file_url,
        "language": language,
        "media_type": media_type,
        "play_count": play_count,
        "artist_name": artist_name,
        "description": description,
        "is_featured": is_featured,
        "uploaded_by": uploaded_by,
        "created_at_dt": created_at_dt,
        "thumbnail_url": thumbnail_url,
        "updated_at_dt": updated_at_dt,
        "duration_seconds": duration_seconds,
    }
    new_media = models.Media(**record_to_be_added)
    db.add(new_media)
    db.commit()
    db.refresh(new_media)
    media_inserted_record = new_media.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"media_inserted_record": media_inserted_record},
    }
    return res


async def get_media_play_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MediaPlayLogs)
    query = query.filter(and_(models.MediaPlayLogs.id == id))

    media_play_logs_one = query.first()

    media_play_logs_one = (
        (
            media_play_logs_one.to_dict()
            if hasattr(media_play_logs_one, "to_dict")
            else vars(media_play_logs_one)
        )
        if media_play_logs_one
        else media_play_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"media_play_logs_one": media_play_logs_one},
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
            """ebjq4SkQq5GMgpCpWzpGcyOtWSB_RnMvFVzugDcGdEw=""",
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


async def get_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Categories)
    query = query.filter(and_(models.Categories.id == id))

    categories_one = query.first()

    categories_one = (
        (
            categories_one.to_dict()
            if hasattr(categories_one, "to_dict")
            else vars(categories_one)
        )
        if categories_one
        else categories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_one": categories_one},
    }
    return res


async def post_categories(
    request: Request,
    db: Session,
    raw_data: schemas.PostCategories,
):
    slug: str = raw_data.slug
    label: str = raw_data.label
    description: str = raw_data.description
    cover_image_url: str = raw_data.cover_image_url
    icon_name: str = raw_data.icon_name
    sort_order: Union[int, float] = raw_data.sort_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "slug": slug,
        "label": label,
        "icon_name": icon_name,
        "sort_order": sort_order,
        "description": description,
        "created_at_dt": created_at_dt,
        "cover_image_url": cover_image_url,
    }
    new_categories = models.Categories(**record_to_be_added)
    db.add(new_categories)
    db.commit()
    db.refresh(new_categories)
    categories_inserted_record = new_categories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_inserted_record": categories_inserted_record},
    }
    return res


async def put_categories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCategoriesId,
):
    id: str = raw_data.id
    slug: str = raw_data.slug
    label: str = raw_data.label
    description: str = raw_data.description
    cover_image_url: str = raw_data.cover_image_url
    icon_name: str = raw_data.icon_name
    sort_order: Union[int, float] = raw_data.sort_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Categories)
    query = query.filter(and_(models.Categories.id == id))
    categories_edited_record = query.first()

    if categories_edited_record:
        for key, value in {
            "id": id,
            "slug": slug,
            "label": label,
            "icon_name": icon_name,
            "sort_order": sort_order,
            "description": description,
            "created_at_dt": created_at_dt,
            "cover_image_url": cover_image_url,
        }.items():
            setattr(categories_edited_record, key, value)

        db.commit()

        db.refresh(categories_edited_record)

        categories_edited_record = (
            categories_edited_record.to_dict()
            if hasattr(categories_edited_record, "to_dict")
            else vars(categories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_edited_record": categories_edited_record},
    }
    return res


async def delete_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Categories)
    query = query.filter(and_(models.Categories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        categories_deleted = record_to_delete.to_dict()
    else:
        categories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_deleted": categories_deleted},
    }
    return res


async def get_admin_moderation_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AdminModerationLogs)
    query = query.filter(and_(models.AdminModerationLogs.id == id))

    admin_moderation_logs_one = query.first()

    admin_moderation_logs_one = (
        (
            admin_moderation_logs_one.to_dict()
            if hasattr(admin_moderation_logs_one, "to_dict")
            else vars(admin_moderation_logs_one)
        )
        if admin_moderation_logs_one
        else admin_moderation_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_moderation_logs_one": admin_moderation_logs_one},
    }
    return res


async def post_admin_moderation_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostAdminModerationLogs,
):
    admin_user_id: Union[int, float] = raw_data.admin_user_id
    media_id: Union[int, float] = raw_data.media_id
    action: str = raw_data.action
    note: str = raw_data.note
    actioned_at_dt: str = convert_to_datetime(raw_data.actioned_at_dt)

    record_to_be_added = {
        "note": note,
        "action": action,
        "media_id": media_id,
        "admin_user_id": admin_user_id,
        "actioned_at_dt": actioned_at_dt,
    }
    new_admin_moderation_logs = models.AdminModerationLogs(**record_to_be_added)
    db.add(new_admin_moderation_logs)
    db.commit()
    db.refresh(new_admin_moderation_logs)
    admin_moderation_logs_inserted_record = new_admin_moderation_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "admin_moderation_logs_inserted_record": admin_moderation_logs_inserted_record
        },
    }
    return res


async def put_admin_moderation_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAdminModerationLogsId,
):
    id: str = raw_data.id
    admin_user_id: Union[int, float] = raw_data.admin_user_id
    media_id: Union[int, float] = raw_data.media_id
    action: str = raw_data.action
    note: str = raw_data.note
    actioned_at_dt: str = convert_to_datetime(raw_data.actioned_at_dt)

    query = db.query(models.AdminModerationLogs)
    query = query.filter(and_(models.AdminModerationLogs.id == id))
    admin_moderation_logs_edited_record = query.first()

    if admin_moderation_logs_edited_record:
        for key, value in {
            "id": id,
            "note": note,
            "action": action,
            "media_id": media_id,
            "admin_user_id": admin_user_id,
            "actioned_at_dt": actioned_at_dt,
        }.items():
            setattr(admin_moderation_logs_edited_record, key, value)

        db.commit()

        db.refresh(admin_moderation_logs_edited_record)

        admin_moderation_logs_edited_record = (
            admin_moderation_logs_edited_record.to_dict()
            if hasattr(admin_moderation_logs_edited_record, "to_dict")
            else vars(admin_moderation_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "admin_moderation_logs_edited_record": admin_moderation_logs_edited_record
        },
    }
    return res


async def delete_admin_moderation_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AdminModerationLogs)
    query = query.filter(and_(models.AdminModerationLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        admin_moderation_logs_deleted = record_to_delete.to_dict()
    else:
        admin_moderation_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_moderation_logs_deleted": admin_moderation_logs_deleted},
    }
    return res


async def post_playlists(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlaylists,
):
    owner_id: Union[int, float] = raw_data.owner_id
    name: str = raw_data.name
    is_favorites: Union[int, float] = raw_data.is_favorites
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "owner_id": owner_id,
        "is_favorites": is_favorites,
        "created_at_dt": created_at_dt,
    }
    new_playlists = models.Playlists(**record_to_be_added)
    db.add(new_playlists)
    db.commit()
    db.refresh(new_playlists)
    playlists_inserted_record = new_playlists.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"playlists_inserted_record": playlists_inserted_record},
    }
    return res


async def put_playlists_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlaylistsId,
):
    id: str = raw_data.id
    owner_id: Union[int, float] = raw_data.owner_id
    name: str = raw_data.name
    is_favorites: Union[int, float] = raw_data.is_favorites
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Playlists)
    query = query.filter(and_(models.Playlists.id == id))
    playlists_edited_record = query.first()

    if playlists_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "owner_id": owner_id,
            "is_favorites": is_favorites,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(playlists_edited_record, key, value)

        db.commit()

        db.refresh(playlists_edited_record)

        playlists_edited_record = (
            playlists_edited_record.to_dict()
            if hasattr(playlists_edited_record, "to_dict")
            else vars(playlists_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"playlists_edited_record": playlists_edited_record},
    }
    return res


async def delete_playlists_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Playlists)
    query = query.filter(and_(models.Playlists.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        playlists_deleted = record_to_delete.to_dict()
    else:
        playlists_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"playlists_deleted": playlists_deleted},
    }
    return res


async def get_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    user_profiles_one = query.first()

    user_profiles_one = (
        (
            user_profiles_one.to_dict()
            if hasattr(user_profiles_one, "to_dict")
            else vars(user_profiles_one)
        )
        if user_profiles_one
        else user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_one": user_profiles_one},
    }
    return res


async def post_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    username: str = raw_data.username
    avatar_url: str = raw_data.avatar_url
    bio: str = raw_data.bio
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "bio": bio,
        "user_id": user_id,
        "username": username,
        "avatar_url": avatar_url,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_user_profiles = models.UserProfiles(**record_to_be_added)
    db.add(new_user_profiles)
    db.commit()
    db.refresh(new_user_profiles)
    user_profiles_inserted_record = new_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_inserted_record": user_profiles_inserted_record},
    }
    return res


async def put_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    username: str = raw_data.username
    avatar_url: str = raw_data.avatar_url
    bio: str = raw_data.bio
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "bio": bio,
            "user_id": user_id,
            "username": username,
            "avatar_url": avatar_url,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(user_profiles_edited_record)

        user_profiles_edited_record = (
            user_profiles_edited_record.to_dict()
            if hasattr(user_profiles_edited_record, "to_dict")
            else vars(user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_edited_record": user_profiles_edited_record},
    }
    return res


async def delete_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_profiles_deleted = record_to_delete.to_dict()
    else:
        user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_deleted": user_profiles_deleted},
    }
    return res


async def get_playlist_media_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlaylistMedia)
    query = query.filter(and_(models.PlaylistMedia.id == id))

    playlist_media_one = query.first()

    playlist_media_one = (
        (
            playlist_media_one.to_dict()
            if hasattr(playlist_media_one, "to_dict")
            else vars(playlist_media_one)
        )
        if playlist_media_one
        else playlist_media_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"playlist_media_one": playlist_media_one},
    }
    return res


async def post_playlist_media(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlaylistMedia,
):
    playlist_id: Union[int, float] = raw_data.playlist_id
    media_id: Union[int, float] = raw_data.media_id
    position_order: Union[int, float] = raw_data.position_order
    added_at_dt: str = convert_to_datetime(raw_data.added_at_dt)

    record_to_be_added = {
        "media_id": media_id,
        "added_at_dt": added_at_dt,
        "playlist_id": playlist_id,
        "position_order": position_order,
    }
    new_playlist_media = models.PlaylistMedia(**record_to_be_added)
    db.add(new_playlist_media)
    db.commit()
    db.refresh(new_playlist_media)
    playlist_media_inserted_record = new_playlist_media.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"playlist_media_inserted_record": playlist_media_inserted_record},
    }
    return res


async def put_playlist_media_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlaylistMediaId,
):
    id: str = raw_data.id
    playlist_id: Union[int, float] = raw_data.playlist_id
    media_id: Union[int, float] = raw_data.media_id
    position_order: Union[int, float] = raw_data.position_order
    added_at_dt: str = convert_to_datetime(raw_data.added_at_dt)

    query = db.query(models.PlaylistMedia)
    query = query.filter(and_(models.PlaylistMedia.id == id))
    playlist_media_edited_record = query.first()

    if playlist_media_edited_record:
        for key, value in {
            "id": id,
            "media_id": media_id,
            "added_at_dt": added_at_dt,
            "playlist_id": playlist_id,
            "position_order": position_order,
        }.items():
            setattr(playlist_media_edited_record, key, value)

        db.commit()

        db.refresh(playlist_media_edited_record)

        playlist_media_edited_record = (
            playlist_media_edited_record.to_dict()
            if hasattr(playlist_media_edited_record, "to_dict")
            else vars(playlist_media_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"playlist_media_edited_record": playlist_media_edited_record},
    }
    return res


async def delete_playlist_media_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlaylistMedia)
    query = query.filter(and_(models.PlaylistMedia.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        playlist_media_deleted = record_to_delete.to_dict()
    else:
        playlist_media_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"playlist_media_deleted": playlist_media_deleted},
    }
    return res


async def put_media_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMediaId,
):
    id: str = raw_data.id
    uploaded_by: Union[int, float] = raw_data.uploaded_by
    title: str = raw_data.title
    description: str = raw_data.description
    file_url: str = raw_data.file_url
    thumbnail_url: str = raw_data.thumbnail_url
    media_type: str = raw_data.media_type
    category: str = raw_data.category
    language: str = raw_data.language
    artist_name: str = raw_data.artist_name
    duration_seconds: Union[int, float] = raw_data.duration_seconds
    play_count: Union[int, float] = raw_data.play_count
    status: str = raw_data.status
    is_featured: Union[int, float] = raw_data.is_featured
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Media)
    query = query.filter(and_(models.Media.id == id))
    media_edited_record = query.first()

    if media_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "status": status,
            "category": category,
            "file_url": file_url,
            "language": language,
            "media_type": media_type,
            "play_count": play_count,
            "artist_name": artist_name,
            "description": description,
            "is_featured": is_featured,
            "uploaded_by": uploaded_by,
            "created_at_dt": created_at_dt,
            "thumbnail_url": thumbnail_url,
            "updated_at_dt": updated_at_dt,
            "duration_seconds": duration_seconds,
        }.items():
            setattr(media_edited_record, key, value)

        db.commit()

        db.refresh(media_edited_record)

        media_edited_record = (
            media_edited_record.to_dict()
            if hasattr(media_edited_record, "to_dict")
            else vars(media_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"media_edited_record": media_edited_record},
    }
    return res


async def delete_media_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Media)
    query = query.filter(and_(models.Media.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        media_deleted = record_to_delete.to_dict()
    else:
        media_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"media_deleted": media_deleted},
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJtb2hpdGF1dG8yNEBnbWFpbC5jb20iLCAidXNlcl9pZCI6ICJiZWRkYmI0MDgyODI0ODBhOTc0ZGUxMDJjMGVjMzM0OCIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJNb2hpdFZlcm1hIiwgInNpZ251cF9xdWVzdGlvbiI6IDAsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzgxNTI0OTE3LCAiZXhwaXJ5X3RpbWUiOiAxNzgxNTI0OTE3ffnyG9E7gAV6q9gbYVuWVhKnIkHxOBsb4jhkSb_oGQa53ZAxf9YIiyCoftyMUAxCVaJXPqluHswcGqd0wtUUrAY",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_75dce83421ee49259c29144e17aaf47b",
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


async def post_media_play_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostMediaPlayLogs,
):
    media_id: Union[int, float] = raw_data.media_id
    user_id: Union[int, float] = raw_data.user_id
    played_at_dt: str = convert_to_datetime(raw_data.played_at_dt)
    play_duration_seconds: Union[int, float] = raw_data.play_duration_seconds

    record_to_be_added = {
        "user_id": user_id,
        "media_id": media_id,
        "played_at_dt": played_at_dt,
        "play_duration_seconds": play_duration_seconds,
    }
    new_media_play_logs = models.MediaPlayLogs(**record_to_be_added)
    db.add(new_media_play_logs)
    db.commit()
    db.refresh(new_media_play_logs)
    media_play_logs_inserted_record = new_media_play_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"media_play_logs_inserted_record": media_play_logs_inserted_record},
    }
    return res


async def put_media_play_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMediaPlayLogsId,
):
    id: str = raw_data.id
    media_id: Union[int, float] = raw_data.media_id
    user_id: Union[int, float] = raw_data.user_id
    played_at_dt: str = convert_to_datetime(raw_data.played_at_dt)
    play_duration_seconds: Union[int, float] = raw_data.play_duration_seconds

    query = db.query(models.MediaPlayLogs)
    query = query.filter(and_(models.MediaPlayLogs.id == id))
    media_play_logs_edited_record = query.first()

    if media_play_logs_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "media_id": media_id,
            "played_at_dt": played_at_dt,
            "play_duration_seconds": play_duration_seconds,
        }.items():
            setattr(media_play_logs_edited_record, key, value)

        db.commit()

        db.refresh(media_play_logs_edited_record)

        media_play_logs_edited_record = (
            media_play_logs_edited_record.to_dict()
            if hasattr(media_play_logs_edited_record, "to_dict")
            else vars(media_play_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"media_play_logs_edited_record": media_play_logs_edited_record},
    }
    return res


async def delete_media_play_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MediaPlayLogs)
    query = query.filter(and_(models.MediaPlayLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        media_play_logs_deleted = record_to_delete.to_dict()
    else:
        media_play_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"media_play_logs_deleted": media_play_logs_deleted},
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

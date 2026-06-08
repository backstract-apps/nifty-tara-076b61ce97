from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AdminModerationLogs(BaseModel):
    admin_user_id: int
    media_id: int
    action: str
    note: Optional[str]=None
    actioned_at_dt: Optional[Any]=None


class ReadAdminModerationLogs(BaseModel):
    admin_user_id: int
    media_id: int
    action: str
    note: Optional[str]=None
    actioned_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Categories(BaseModel):
    slug: str
    label: str
    description: Optional[str]=None
    cover_image_url: Optional[str]=None
    icon_name: Optional[str]=None
    sort_order: int
    created_at_dt: Optional[Any]=None


class ReadCategories(BaseModel):
    slug: str
    label: str
    description: Optional[str]=None
    cover_image_url: Optional[str]=None
    icon_name: Optional[str]=None
    sort_order: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Media(BaseModel):
    uploaded_by: int
    title: str
    description: Optional[str]=None
    file_url: str
    thumbnail_url: Optional[str]=None
    media_type: str
    category: str
    language: Optional[str]=None
    artist_name: Optional[str]=None
    duration_seconds: Optional[Union[int, float]]=None
    play_count: int
    status: str
    is_featured: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadMedia(BaseModel):
    uploaded_by: int
    title: str
    description: Optional[str]=None
    file_url: str
    thumbnail_url: Optional[str]=None
    media_type: str
    category: str
    language: Optional[str]=None
    artist_name: Optional[str]=None
    duration_seconds: Optional[Union[int, float]]=None
    play_count: int
    status: str
    is_featured: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MediaPlayLogs(BaseModel):
    media_id: int
    user_id: Optional[Union[int, float]]=None
    played_at_dt: Optional[Any]=None
    play_duration_seconds: Optional[Union[int, float]]=None


class ReadMediaPlayLogs(BaseModel):
    media_id: int
    user_id: Optional[Union[int, float]]=None
    played_at_dt: Optional[Any]=None
    play_duration_seconds: Optional[Union[int, float]]=None
    class Config:
        from_attributes = True


class PlaylistMedia(BaseModel):
    playlist_id: int
    media_id: int
    position_order: int
    added_at_dt: Optional[Any]=None


class ReadPlaylistMedia(BaseModel):
    playlist_id: int
    media_id: int
    position_order: int
    added_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Playlists(BaseModel):
    owner_id: int
    name: str
    is_favorites: int
    created_at_dt: Optional[Any]=None


class ReadPlaylists(BaseModel):
    owner_id: int
    name: str
    is_favorites: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: int
    username: str
    avatar_url: Optional[str]=None
    bio: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: int
    username: str
    avatar_url: Optional[str]=None
    bio: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostMedia(BaseModel):
    uploaded_by: int = Field(...)
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    file_url: str = Field(..., max_length=100)
    thumbnail_url: Optional[str]=None
    media_type: str = Field(..., max_length=10)
    category: str = Field(..., max_length=20)
    language: Optional[str]=None
    artist_name: Optional[str]=None
    duration_seconds: Optional[int]=None
    play_count: int = Field(...)
    status: str = Field(..., max_length=20)
    is_featured: int = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCategories(BaseModel):
    slug: str = Field(..., max_length=50)
    label: str = Field(..., max_length=100)
    description: Optional[str]=None
    cover_image_url: Optional[str]=None
    icon_name: Optional[str]=None
    sort_order: int = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCategoriesId(BaseModel):
    id: str = Field(..., max_length=100)
    slug: str = Field(..., max_length=50)
    label: str = Field(..., max_length=100)
    description: Optional[str]=None
    cover_image_url: Optional[str]=None
    icon_name: Optional[str]=None
    sort_order: int = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAdminModerationLogs(BaseModel):
    admin_user_id: int = Field(...)
    media_id: int = Field(...)
    action: str = Field(..., max_length=20)
    note: Optional[str]=None
    actioned_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAdminModerationLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    admin_user_id: int = Field(...)
    media_id: int = Field(...)
    action: str = Field(..., max_length=20)
    note: Optional[str]=None
    actioned_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlaylists(BaseModel):
    owner_id: int = Field(...)
    name: str = Field(..., max_length=100)
    is_favorites: int = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlaylistsId(BaseModel):
    id: str = Field(..., max_length=100)
    owner_id: int = Field(...)
    name: str = Field(..., max_length=100)
    is_favorites: int = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserProfiles(BaseModel):
    user_id: int = Field(...)
    username: str = Field(..., max_length=50)
    avatar_url: Optional[str]=None
    bio: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    username: str = Field(..., max_length=50)
    avatar_url: Optional[str]=None
    bio: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlaylistMedia(BaseModel):
    playlist_id: int = Field(...)
    media_id: int = Field(...)
    position_order: int = Field(...)
    added_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlaylistMediaId(BaseModel):
    id: str = Field(..., max_length=100)
    playlist_id: int = Field(...)
    media_id: int = Field(...)
    position_order: int = Field(...)
    added_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMediaId(BaseModel):
    id: str = Field(..., max_length=100)
    uploaded_by: int = Field(...)
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    file_url: str = Field(..., max_length=100)
    thumbnail_url: Optional[str]=None
    media_type: str = Field(..., max_length=10)
    category: str = Field(..., max_length=20)
    language: Optional[str]=None
    artist_name: Optional[str]=None
    duration_seconds: Optional[int]=None
    play_count: int = Field(...)
    status: str = Field(..., max_length=20)
    is_featured: int = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostMediaPlayLogs(BaseModel):
    media_id: int = Field(...)
    user_id: Optional[int]=None
    played_at_dt: Optional[str]=None
    play_duration_seconds: Optional[int]=None

    class Config:
        from_attributes = True



class PutMediaPlayLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    media_id: Union[int, float] = Field(...)
    user_id: Optional[Union[int, float]]=None
    played_at_dt: Optional[str]=None
    play_duration_seconds: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlaylistsIdQueryParams(BaseModel):
    """Query parameter validation for get_playlists_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMediaIdQueryParams(BaseModel):
    """Query parameter validation for get_media_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMediaPlayLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_media_play_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for get_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAdminModerationLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_admin_moderation_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAdminModerationLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_admin_moderation_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlaylistsIdQueryParams(BaseModel):
    """Query parameter validation for delete_playlists_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlaylistMediaIdQueryParams(BaseModel):
    """Query parameter validation for get_playlist_media_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlaylistMediaIdQueryParams(BaseModel):
    """Query parameter validation for delete_playlist_media_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMediaIdQueryParams(BaseModel):
    """Query parameter validation for delete_media_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMediaPlayLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_media_play_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True

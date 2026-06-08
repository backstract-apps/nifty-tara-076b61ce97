from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class AdminModerationLogs(Base):
    __tablename__ = "admin_moderation_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    admin_user_id = Column(Integer)
    media_id = Column(Integer)
    action = Column(String)
    note = Column(String, nullable=True)
    actioned_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Categories(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    slug = Column(String)
    label = Column(String)
    description = Column(String, nullable=True)
    cover_image_url = Column(String, nullable=True)
    icon_name = Column(String, nullable=True)
    sort_order = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Media(Base):
    __tablename__ = "media"

    id = Column(Integer, primary_key=True, autoincrement=True)
    uploaded_by = Column(Integer)
    title = Column(String)
    description = Column(String, nullable=True)
    file_url = Column(String)
    thumbnail_url = Column(String, nullable=True)
    media_type = Column(String)
    category = Column(String)
    language = Column(String, nullable=True)
    artist_name = Column(String, nullable=True)
    duration_seconds = Column(Integer, nullable=True)
    play_count = Column(Integer)
    status = Column(String)
    is_featured = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class MediaPlayLogs(Base):
    __tablename__ = "media_play_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    media_id = Column(Integer)
    user_id = Column(Integer, nullable=True)
    played_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    play_duration_seconds = Column(Integer, nullable=True)


class PlaylistMedia(Base):
    __tablename__ = "playlist_media"

    id = Column(Integer, primary_key=True, autoincrement=True)
    playlist_id = Column(Integer)
    media_id = Column(Integer)
    position_order = Column(Integer)
    added_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Playlists(Base):
    __tablename__ = "playlists"

    id = Column(Integer, primary_key=True, autoincrement=True)
    owner_id = Column(Integer)
    name = Column(String)
    is_favorites = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserProfiles(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    username = Column(String)
    avatar_url = Column(String, nullable=True)
    bio = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))



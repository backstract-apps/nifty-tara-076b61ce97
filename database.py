

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-75dce83421ee49259c29144e17aaf47b-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODA5MjAwODksInAiOnsicm9hIjp7Im5zIjpbIjAxOWVhNzFiLWVlMDEtN2QwOS1iNTU2LTQzNDIyMWExODg3YiJdfSwicnciOnsibnMiOlsiMDE5ZWE3MWItZWUwMS03ZDA5LWI1NTYtNDM0MjIxYTE4ODdiIl19fSwicmlkIjoiYmZmYjI0YWYtZjEwZS00YmQ4LThlMDktNzIxZjk0YmY0MGU5In0.7uVE20BGcXQmk-vRhMij_jfOcOJdZfAWJ6A753wx2Fyq111iijVEPS80ANGbUd8AtgjtCrXdnAhYQv13usFLBw",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()


import json
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, UploadFile, status
from fastapi.concurrency import asynccontextmanager
from sqlalchemy import select
from sqlalchemy.orm import Session

import models
from database import engine, get_db
from dockerManager import run_container
from schemas import UserCreate, UserResponse

# for endpoints that need a db connection db: Annotated[Sessoin, Depends(get_db())]
# db.app(model)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    yield
    # shutdown
    await engine.dispose()


app = FastAPI()


@app.get("/")
def home():
    return {"gretting": "Hello World"}


@app.post(
    "/api/create_user", response_model=UserResponse, status_code=status.HTTP_201_CREATED
)
def create_user(user: UserCreate, db: Annotated[Session, Depends(get_db)]):
    new_user = models.User(screen_name=user.screen_name, sluname=user.slu_name)

    db.add(new_user)
    db.commit
    db.refresh(new_user)
    return new_user

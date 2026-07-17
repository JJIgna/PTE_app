import json
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, UploadFile
from fastapi.concurrency import asynccontextmanager
from sqlalchemy import select
from sqlalchemy.orm import Session

import models
from database import engine, get_db
from dockerManager import run_container
from schemas import Submission

# for endpoints that need a db connection db: Annotated[Sessoin, Depends(get_db())]
# db.app(model)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    yield
    await engine.dispose()


app = FastAPI()


@app.get("/")
def home():
    return {"gretting": "Hello World"}


@app.post("/sub", response_model=Submission)
def submit(file: UploadFile):
    p = Path("submission/submission.sql")
    content = file.file
    p.write_text(content.read().decode())
    content.close()
    Submission.file = file.filename
    return Submission


@app.get("/results")
def results():
    r = run_container()
    print(r)
    p = Path("./results/results.json")
    with p.open() as f:
        content = json.load(f)
    return content

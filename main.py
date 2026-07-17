<<<<<<< HEAD
=======
from fastapi import FastAPI, UploadFile, Depends
from schemas import Submission
from pathlib import Path
from dockerManager import run_container
>>>>>>> 9962aae (sync)
import json
from pathlib import Path

from fastapi import FastAPI, UploadFile

from dockerManager import run_container
from schemas import Submission

# lifespan

from typing import Annotated

from sqlalchemy import select
from sqlalchemy.orm import Session

import models
from database import Base, engine, get_db

# for endpoints that need a db connection db: Annotated[Sessoin, Depends(get_db())]
# db.app(model)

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

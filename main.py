import json
from pathlib import Path

from fastapi import FastAPI, UploadFile

from dockerManager import run_container
from schemas import Submission

# lifespan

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

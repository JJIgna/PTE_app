from fastapi import FastAPI, UploadFile
from schemas import Submission
from pathlib import Path
from subprocess import run
import json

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
    run("docker compose run --rm PTE", shell=True)
    p = Path("./results/results.json")
    with p.open() as f:
        content = json.load(f)
    return content


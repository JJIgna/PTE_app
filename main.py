from fastapi import FastAPI, UploadFile
from schemas import Submission

app = FastAPI()

@app.post("/sub", response_model=Submission)
def submit(file: UploadFile):
    
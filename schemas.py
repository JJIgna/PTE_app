from pydantic import BaseModel

class Submission(BaseModel):
    file: str
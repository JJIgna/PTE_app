from pydantic import BaseModel, ConfigDict, Field


class UserBase(BaseModel):
    screen_name: str = Field(min_length=1, max_length=50)
    slu_name: str = Field(min_length=8, max_length=20)
    account_type: str = Field()


class UserCreate(UserBase):
    pass


class UserResponse(UserBase):
    model_config = ConfigDict(from_attributes=True)


class FileBase(BaseModel):
    name: str
    owner_email: str


class FileCreate(FileBase):
    pass


class FileResponse(FileBase):
    model_config = ConfigDict(from_attributes=True)

    content: str
    file_hash: str


class EnvironmentBase(BaseModel):
    image: str = Field(min_length=3, max_length=20)
    semester: str = Field(min_length=4, max_length=6)
    year: str = Field(min_length=4, max_length=4)
    assignment_name: str = Field(min_length=3, max_length=20)
    point_total: int = Field()


class EnvironmentCreate(EnvironmentBase):
    pass


class EnvironmentResponse(EnvironmentBase):
    model_config = ConfigDict(from_attributes=True)


class ResultBase(BaseModel):
    result_json: str
    env: str
    file: str
    score: str
    testee: str


class ResultCreate(BaseModel):
    pass


class ResultResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

class ResultIdentify(BaseModel):
    image: str
    fHash: str
    email: str

class GetResult(BaseModel):
    json: str
    score: str

class GitHubPoll(BaseModel):
    device_code: str
    grant_type: str

class GitHubResponse(BaseModel):
    device_code: str = Field()
    user_code: str = Field()
    verification_uri: str = Field()
    interval: str = Field()
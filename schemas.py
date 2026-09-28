from pydantic import BaseModel, ConfigDict, Field


class UserBase(BaseModel):
    screen_name: str = Field(min_length=1, max_length=50)
    slu_name: str = Field(min_length=8, max_length=8)


class UserCreate(UserBase):
    pass


class UserResponse(UserBase):
    model_config = ConfigDict(from_attributes=True)


class FileBase(BaseModel):
    name: str
    content: str
    owner: str
    file_hash: str


class FileCreate(FileBase):
    pass


class FileResponse(FileBase):
    model_config = ConfigDict(from_attributes=True)


class EnvironmentBase(BaseModel):
    image: str = Field(min_length=3, max_length=20)


class EnvironmentCreate(EnvironmentBase):
    pass


class EnvironmentResponse(EnvironmentBase):
    model_config = ConfigDict(from_attributes=True)


class ResultBase(BaseModel):
    json: str
    env: str
    file: str
    score: str


class ResultCreate(BaseModel):
    pass


class ResultResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

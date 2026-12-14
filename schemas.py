from pydantic import BaseModel, ConfigDict, Field


class UserBase(BaseModel):
    screen_name: str = Field(
        min_length=1, max_length=50, description="Screen Name of User"
    )
    email: str = Field(min_length=8, max_length=20, description="GitHub email of User")
    account_type: str = Field(description="User Permission Status")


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
    image: str = Field(
        min_length=3,
        max_length=20,
        description="Name of docker image for specified assignment",
    )
    semester: str = Field(min_length=4, max_length=6)
    year: str = Field(min_length=4, max_length=4)
    assignment_name: str = Field(min_length=3, max_length=20)
    point_total: int = Field()


class EnvironmentCreate(EnvironmentBase):
    pass


class EnvironmentResponse(EnvironmentBase):
    model_config = ConfigDict(from_attributes=True)


class ResultBase(BaseModel):
    result_json: str = Field(description="Raw JSON result from teh autograder")
    env: str = Field(description="Image")
    file: str
    score: str
    testee: str = Field(description="Email of testee")


class ResultCreate(ResultBase):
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
    device_code: str = Field(description="Device code given by GitHub")
    grant_type: str = Field(description="Grant type given by Github")


class GitHubResponse(BaseModel):
    device_code: str = Field(description="Device code given by GitHub")
    user_code: str = Field(description="Grant type given by Github")
    verification_uri: str = Field(description="URI to poll for access token")
    interval: str = Field(description="Interval to wait between polling URI")

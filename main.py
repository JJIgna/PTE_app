import hashlib
from contextlib import asynccontextmanager
from os import getenv
from typing import Annotated

import httpx
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, UploadFile, status
from sqlalchemy import Numeric, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql.expression import cast, func
from starlette.responses import RedirectResponse

import models
from config import settings
from database import engine, get_db
from dockerManager import run_contianer
from schemas import (
    EnvironmentCreate,
    EnvironmentResponse,
    FileResponse,
    GetResult,
    GitHubPoll,
    GitHubResponse,
    ResultCreate,
    ResultIdentify,
    ResultResponse,
    UserCreate,
    UserResponse,
)

# uv run fastapi dev --host 0.0.0.0 --port 8000
# for endpoints that need a db connection db: Annotated[Sessoin, Depends(get_db())]
# db.app(model)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    yield
    # shutdown
    await engine.dispose()


app = FastAPI(lifespan=lifespan)


@app.get("/")
async def home():
    return {"gretting": "hello I love testing"}


# create user
@app.post(
    "/api/create_user", response_model=UserResponse, status_code=status.HTTP_201_CREATED
)
async def create_user(user: UserCreate, db: Annotated[AsyncSession, Depends(get_db)]):
    result = await db.execute(
        select(models.Pte_User).where(models.Pte_User.slu_name == user.slu_name),
    )
    existing_user = result.scalars().first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User under entered slu email already exists",
        )

    new_pte_user = models.Pte_User(screen_name=user.screen_name, slu_name=user.slu_name)

    db.add(new_pte_user)
    await db.commit()
    db.refresh(new_pte_user)
    return new_pte_user


# submit file
@app.post(
    "/api/{user}/submit_file",
    response_model=FileResponse,
    status_code=status.HTTP_201_CREATED,
)
async def submit_file(
    file: UploadFile, user, db: Annotated[AsyncSession, Depends(get_db)]
):
    result = await db.execute(
        select(models.Pte_User).where(models.Pte_User.slu_name == user),
    )
    existing_user = result.scalars().first()
    if not existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="file owner does not exist",
        )

    f = file.file
    content = f.read().decode("utf-8")
    f.seek(0)
    file_hash = hashlib.file_digest(file.file, "sha256").hexdigest()

    result = await db.execute(
        select(models.SubmittedFile).where(models.SubmittedFile.file_hash == file_hash),
    )
    existing_file = result.scalars().first()
    if existing_file:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File already exists",
        )

    new_file = models.SubmittedFile(
        name=file.filename, content=content, owner=user, file_hash=file_hash
    )

    db.add(new_file)
    await db.commit()
    await db.refresh(new_file)

    return new_file


# add_environment
@app.post(
    "/api/create_environment",
    response_model=EnvironmentResponse,
    status_code=status.HTTP_201_CREATED,
)
async def add_environment(
    env: EnvironmentCreate, db: Annotated[AsyncSession, Depends(get_db)]
):
    result = await db.execute(
        select(models.Environment).where(models.Environment.image == env.image),
    )
    existing_image = result.scalars().first()
    if existing_image:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="image already exists",
        )

    new_image = models.Environment(
        image=env.image,
        semester=env.semester,
        year=env.year,
        assignment_name=env.assignment_name,
        point_total=env.point_total,
    )

    db.add(new_image)
    await db.commit()
    await db.refresh(new_image)
    return new_image


# results
@app.post(
    "/api/add_results",
    response_model=ResultResponse,
    status_code=status.HTTP_201_CREATED,
)
async def add_results(
    result: ResultCreate, db: Annotated[AsyncSession, Depends(get_db)]
):
    user_check = await db.execute(
        select(models.Pte_User).where(models.Pte_User.slu_name == result.testee),
    )
    existing_user = user_check.scalars().first()
    if not existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="testee does not exist",
        )

    image_check = await db.execute(
        select(models.Environment).where(models.Environment.image == result.env),
    )
    existing_image = image_check.scalars().first()
    if not existing_image:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="test does not exist",
        )

    file_check = await db.execute(
        select(models.SubmittedFile).where(
            models.SubmittedFile.file_hash == result.file
        ),
    )
    existing_file = file_check.scalars().first()
    if not existing_file:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File does not exist",
        )

    new_result = models.Result(
        result_json=result.result_json,
        env=result.env,
        test_file=result.file,
        testee=result.testee,
        score=result.score,
    )

    db.add(new_result)
    await db.commit()
    await db.refresh(new_result)
    return new_result


@app.post("/api/result", response_model=GetResult, status_code=status.HTTP_200_OK)
async def get_results(
    db: Annotated[AsyncSession, Depends(get_db)], result_keys: ResultIdentify
):
    result = await db.execute(
        select(models.Result.result_json, models.Result.score).where(
            models.Result.env == result_keys.image,
            models.Result.test_file == result_keys.fHash,
            models.Result.testee == result_keys.slu_name,
        )
    )
    content = result.fetchone()

    retrieved = GetResult(json=content[0], score=content[1])
    return retrieved


# run_pte
@app.post("/api/run_pte", response_model=ResultIdentify, status_code=status.HTTP_200_OK)
async def run_pte(pte: ResultIdentify):
    run_contianer(pte.image, pte.fHash, pte.slu_name)
    return pte


# average aggregate endpoints


# student average
@app.get("/api/average/student", status_code=status.HTTP_200_OK)
async def stu_avg(db: Annotated[AsyncSession, Depends(get_db)]):
    stu_maxs = (
        select(
            models.Result.testee_id,
            models.Result.image,
            func.max(cast(models.Result.score, Numeric)).label("max"),
        )
        .group_by(models.Result.testee_id, models.Result.image)
        .order_by(models.Result.testee_id, models.Result.image)
        .subquery()
    )
    q = await db.execute(
        select(
            stu_maxs.c.testee_id,
            (
                func.sum(stu_maxs.c.max)
                / select(func.sum(models.Environment.point_total))
            )
            * 100,
        )
        .group_by(stu_maxs.c.testee_id)
        .order_by(stu_maxs.c.testee_id)
    )
    content = q.fetchall()
    result = {}
    for r in range(len(content)):
        result[content[r][0]] = float(content[r][1])
    return result


@app.get("/api/average/stundet/{stu_id}", status_code=status.HTTP_200_OK)
async def stu_avg_specific(db: Annotated[AsyncSession, Depends(get_db)], stu_id):
    result = await db.execute(
        select(models.Pte_User).where(models.Pte_User.slu_id == stu_id),
    )
    existing_user = result.scalars().first()
    if not existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="user does not exist",
        )

    stu_maxs = (
        select(
            models.Result.testee_id,
            models.Result.image,
            func.max(cast(models.Result.score, Numeric)).label("max"),
        )
        .group_by(models.Result.testee_id, models.Result.image)
        .order_by(models.Result.testee_id, models.Result.image)
        .subquery()
    )
    q = await db.execute(
        select(
            stu_maxs.c.testee_id,
            (
                func.sum(stu_maxs.c.max)
                / select(func.sum(models.Environment.point_total))
            )
            * 100,
        )
        .group_by(stu_maxs.c.testee_id)
        .where(stu_maxs.c.testee_id == stu_id)
    )
    content = q.fetchall()
    result = {}
    for r in range(len(content)):
        result[content[r][0]] = float(content[r][1])
    return result


# assignment average
@app.get("/api/average/assignment", status_code=status.HTTP_200_OK)
async def assign_avg(db: Annotated[AsyncSession, Depends(get_db)]):
    stu_maxs = (
        select(
            models.Result.testee_id,
            models.Result.image,
            func.max(cast(models.Result.score, Numeric)).label("max"),
        )
        .group_by(models.Result.testee_id, models.Result.image)
        .order_by(models.Result.testee_id, models.Result.image)
        .subquery()
    )
    q = await db.execute(
        select(
            stu_maxs.c.image,
            (
                func.avg(stu_maxs.c.max)
                / func.cast(models.Environment.point_total, Numeric)
            )
            * 100,
        )
        .join_from(stu_maxs, models.Environment)
        .group_by(stu_maxs.c.image, models.Environment.point_total)
        .order_by(stu_maxs.c.image)
    )
    content = q.fetchall()
    result = {}
    for r in range(len(content)):
        result[content[r][0]] = round(float(content[r][1]), 1)
    return result


@app.get("/api/average/assignment/{image}", status_code=status.HTTP_200_OK)
async def assign_avg_specific(db: Annotated[AsyncSession, Depends(get_db)], image):
    result = await db.execute(
        select(models.Environment).where(models.Environment.image == image),
    )
    existing_image = result.scalars().first()
    if not existing_image:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="assignment does not exist",
        )

    stu_maxs = (
        select(
            models.Result.testee_id,
            models.Result.image,
            func.max(cast(models.Result.score, Numeric)).label("max"),
        )
        .group_by(models.Result.testee_id, models.Result.image)
        .order_by(models.Result.testee_id, models.Result.image)
        .subquery()
    )
    q = await db.execute(
        select(
            stu_maxs.c.image,
            (
                func.avg(stu_maxs.c.max)
                / func.cast(models.Environment.point_total, Numeric)
            )
            * 100,
        )
        .join_from(stu_maxs, models.Environment)
        .group_by(stu_maxs.c.image, models.Environment.point_total)
        .where(models.Environment.image == image)
    )
    content = q.fetchall()
    result = {}
    for r in range(len(content)):
        result[content[r][0]] = round(float(content[r][1]), 1)
    return result


# class average
@app.get("/api/average/class", status_code=status.HTTP_200_OK)
async def class_avg(db: Annotated[AsyncSession, Depends(get_db)]):
    stu_maxs = (
        select(
            models.Result.testee_id,
            models.Result.image,
            func.max(cast(models.Result.score, Numeric)).label("max"),
        )
        .group_by(models.Result.testee_id, models.Result.image)
        .order_by(models.Result.testee_id, models.Result.image)
        .subquery()
    )
    stu_totals = select(func.sum(stu_maxs.c.max).label("total")).group_by(
        stu_maxs.c.testee_id
    )
    q = await db.execute(
        select(
            (
                func.avg(stu_totals.c.total)
                / select(func.sum(models.Environment.point_total))
            )
            * 100,
        )
    )
    content = q.scalar_one()
    return content


# authentication


@app.post("/github-login")
async def github_login():
    github_client_id = settings.github_client_id
    with httpx.Client() as client:
        response = client.post(
            url="https://github.com/login/device/code",
            data={"client_id": f"{github_client_id}"},
            headers={"Accept": "application/json"},
        )
    content = response.json()
    return content


@app.get("/github-login-device")
async def github_login_device():
    github_client_id = settings.github_client_id
    return RedirectResponse(
        f"https://github.com/login/device/code?client_id={github_client_id}",
        status_code=status.HTTP_302_FOUND,
    )


@app.post("/github-poll")
async def github_poll(poll_data: GitHubPoll):
    github_client_id = settings.github_client_id
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "https://github.com/login/oauth/access_token",
            data={
                "client_id": f"{github_client_id}",
                "device_code": f"{poll_data.device_code}",
                "grant_type": f"{poll_data.grant_type}",
            },
            headers={"Accept": "application/json"},
        )
        return response.json()


@app.get("/github-code")
async def github_code(code: str):
    github_client_id = settings.github_client_id
    github_client_secret = settings.github_client_secret
    params = {
        "client_id": github_client_id,
        "client_secret": github_client_secret,
        "code": code,
    }
    headers = {"Accept": "application/json"}
    async with httpx.AsyncClient() as client:
        response = await client.post(
            url="https://github.com/login/oauth/access_token",
            params=params,
            headers=headers,
        )
    response_json = response.json()
    access_token = response_json["access_token"]
    headers.update({"Authorization": f"Bearer {access_token}"})
    async with httpx.AsyncClient() as client:
        response = await client.get("https://api.github.com/user", headers=headers)
    return response.json()

import hashlib
from contextlib import asynccontextmanager
from os import getenv
from typing import Annotated

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, UploadFile, status
from sqlalchemy import Numeric, select
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.schema import MetaData
from sqlalchemy.sql.expression import cast, func

import models
from database import engine, get_db
from dockerManager import run_contianer
from schemas import (
    EnvironmentCreate,
    EnvironmentResponse,
    FileResponse,
    GetResult,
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
    q = await db.execute(
        select(
            models.Result.testee_id,
            models.Result.image,
            func.max(cast(models.Result.score, Numeric)),
        )
        .group_by(models.Result.testee_id, models.Result.image)
        .order_by(models.Result.testee_id, models.Result.image)
    )
    content = q.fetchall()
    print(len(content))
    result = {}
    for r in range(len(content)):
        print(content[r])
        result[content[r][0]] = (content[r][1], content[r][2])
    print(result)
    return result


# @app.get("/api/average/student/{slu_id}", status_code=status.HTTP_200_OK)
# async def stu_avg_ind(db: Annotated[AsyncSession, Depends(get_db)], id):
#
#     user_check = await db.execute(
#             select(models.Pte_User).where(models.Pte_User.slu_name == result.testee),
#         )
#     existing_user = user_check.scalars().first()
#     if not existing_user:
#             raise HTTPException(
#                 status_code=status.HTTP_400_BAD_REQUEST,
#                 detail="testee does not exist",
#             )
#
#     avg = await db.execute(text("select * from stu_avg where slu_id=:id").bindparams(id=id))
#     content = avg.fetchone()
#     return content

# assingment average
# @app.get("/api/average/class", status_code=status.HTTP_200_OK)
# async def slass_avg(db: Annotated[AsyncSession, Depends(get_db)]):
#     avg = await db.execute(text("select * from class_avg"))
#     content = avg.fetchall()
#     result = {}
#     for r in content:
#         result[r[0]] = r[1]
#     return result

# class average

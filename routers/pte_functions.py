import hashlib
from typing import Annotated

import httpx
from fastapi import APIRouter, Depends, HTTPException, Path, UploadFile, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

import models
from database import get_db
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

router = APIRouter()


# create user
@router.post(
    "/create_user/{token}",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new user.",
)
async def create_user(
    user: UserCreate,
    token: Annotated[str, Path(title="user access token")],
    db: Annotated[AsyncSession, Depends(get_db)],
):

    headers = {"Authorization": f"Bearer {token}"}
    with httpx.Client() as client:
        response = client.get("https://api.github.com/user", headers=headers)
    github_email = response.json()["email"]
    if github_email != user.email:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not authenticate user. Given email does not match github email.",
        )

    result = await db.execute(
        select(models.Pte_User).where(models.Pte_User.email == user.email),
    )
    existing_user = result.scalars().first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User under entered slu email already exists",
        )

    new_pte_user = models.Pte_User(
        screen_name=user.screen_name, email=user.email, account_type=user.account_type
    )

    db.add(new_pte_user)
    await db.commit()
    db.refresh(new_pte_user)
    return new_pte_user


# submit file
@router.post(
    "/{email}/submit_file/{token}",
    response_model=FileResponse,
    status_code=status.HTTP_201_CREATED,
)
async def submit_file(
    file: UploadFile,
    token: Annotated[str, Path(title="user access token")],
    email: str,
    db: Annotated[AsyncSession, Depends(get_db)],
):

    headers = {"Authorization": f"Bearer {token}"}
    with httpx.Client() as client:
        response = client.get("https://api.github.com/user", headers=headers)
    github_email = response.json()["email"]
    if github_email != email:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not authenticate user. Given email does not match github email.",
        )

    result = await db.execute(
        select(models.Pte_User).where(models.Pte_User.email == email),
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
        name=file.filename, content=content, owner_email=email, file_hash=file_hash
    )

    db.add(new_file)
    await db.commit()
    await db.refresh(new_file)

    return new_file


# add_environment
@router.post(
    "/create_environment",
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
@router.post(
    "/add_results",
    response_model=ResultResponse,
    status_code=status.HTTP_201_CREATED,
)
async def add_results(
    result: ResultCreate, db: Annotated[AsyncSession, Depends(get_db)]
):
    user_check = await db.execute(
        select(models.Pte_User).where(models.Pte_User.email == result.testee),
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
        image=result.env,
        test_file_hash=result.file,
        testee_email=result.testee,
        score=result.score,
    )

    db.add(new_result)
    await db.commit()
    await db.refresh(new_result)
    return new_result


@router.post(
    "/result/{token}", response_model=GetResult, status_code=status.HTTP_200_OK
)
async def get_results(
    db: Annotated[AsyncSession, Depends(get_db)],
    token: Annotated[str, Path(title="user access token")],
    result_keys: ResultIdentify,
):
    headers = {"Authorization": f"Bearer {token}"}
    with httpx.Client() as client:
        response = client.get("https://api.github.com/user", headers=headers)
    github_email = response.json()["email"]
    if github_email != result_keys.email:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not authenticate user. Given email does not match github email.",
        )

    result = await db.execute(
        select(models.Result.result_json, models.Result.score).where(
            models.Result.image == result_keys.image,
            models.Result.test_file_hash == result_keys.fHash,
            models.Result.testee_email == result_keys.email,
        )
    )
    content = result.fetchone()

    retrieved = GetResult(json=content[0], score=content[1])
    return retrieved


# run_pte
@router.post(
    "/run_pte/{token}",
    response_model=ResultIdentify,
    status_code=status.HTTP_200_OK,
    description="Runs the given image to test a file.",
)
async def run_pte(
    token: Annotated[str, Path(title="user access token")], pte: ResultIdentify
):

    headers = {"Authorization": f"Bearer {token}"}
    with httpx.Client() as client:
        response = client.get("https://api.github.com/user", headers=headers)
    github_email = response.json()["email"]
    if github_email != pte.email:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not authenticate user. Given email does not match github email.",
        )

    run_contianer(pte.image, pte.fHash, pte.email)
    return pte

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import Numeric, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql.expression import cast, func

import models
from database import get_db

router = APIRouter()


# student average
@router.get("/student", status_code=status.HTTP_200_OK)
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


@router.get("/stundet/{stu_id}", status_code=status.HTTP_200_OK)
async def stu_avg_specific(db: Annotated[AsyncSession, Depends(get_db)], stu_id: str):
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
@router.get("/assignment", status_code=status.HTTP_200_OK)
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


@router.get("/assignment/{image}", status_code=status.HTTP_200_OK)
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
@router.get("/class", status_code=status.HTTP_200_OK)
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

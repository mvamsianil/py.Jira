from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.models import (
    IssueStatus,
    IssueType,
    Priority,
    User,
)
from app.database.session import get_db
from app.schemas.reference_data import (
    IssueStatusResponse,
    IssueTypeResponse,
    PriorityResponse,
)


router = APIRouter(
    tags=["Reference Data"],
    dependencies=[Depends(get_current_user)],
)


@router.get(
    "/issue-types",
    response_model=list[IssueTypeResponse],
)
def get_issue_types(db: Session = Depends(get_db)):
    statement = select(IssueType).order_by(IssueType.name)
    return list(db.scalars(statement).all())


@router.get(
    "/issue-statuses",
    response_model=list[IssueStatusResponse],
)
def get_issue_statuses(db: Session = Depends(get_db)):
    statement = select(IssueStatus).order_by(IssueStatus.name)
    return list(db.scalars(statement).all())


@router.get(
    "/priorities",
    response_model=list[PriorityResponse],
)
def get_priorities(db: Session = Depends(get_db)):
    statement = select(Priority).order_by(Priority.rank)
    return list(db.scalars(statement).all())

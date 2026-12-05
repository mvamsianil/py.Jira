from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.models import User
from app.database.session import get_db
from app.repositories.issue_repository import IssueRepository
from app.schemas.issue import IssueCreate, IssueResponse
from app.services.issue_service import IssueService


router = APIRouter(tags=["Issues"])


@router.post(
    "/projects/{project_id}/issues",
    response_model=IssueResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_issue(
    project_id: UUID,
    payload: IssueCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return IssueService.create_issue(
        db=db,
        project_id=project_id,
        current_user_id=current_user.id,
        payload=payload,
    )


@router.get(
    "/projects/{project_id}/issues",
    response_model=list[IssueResponse],
)
def list_project_issues(
    project_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    project = IssueRepository.get_owned_project(
        db, project_id, current_user.id
    )

    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found",
        )

    issues = IssueRepository.list_by_project(db, project_id)

    return [
        {
            "id": issue.id,
            "issue_number": issue.issue_number,
            "issue_key": f"{project.project_key}-{issue.issue_number}",
            "title": issue.title,
            "description": issue.description,
            "project_id": issue.project_id,
            "issue_type_id": issue.issue_type_id,
            "status_id": issue.status_id,
            "priority_id": issue.priority_id,
            "reporter_id": issue.reporter_id,
            "assignee_id": issue.assignee_id,
            "due_date": issue.due_date,
            "created_at": issue.created_at,
            "updated_at": issue.updated_at,
        }
        for issue in issues
    ]


@router.get(
    "/issues/{issue_id}",
    response_model=IssueResponse,
)
def get_issue(
    issue_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    issue = IssueRepository.get_by_id(db, issue_id)

    if issue is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue not found",
        )

    project = IssueRepository.get_owned_project(
        db, issue.project_id, current_user.id
    )

    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue not found",
        )

    return {
        "id": issue.id,
        "issue_number": issue.issue_number,
        "issue_key": f"{project.project_key}-{issue.issue_number}",
        "title": issue.title,
        "description": issue.description,
        "project_id": issue.project_id,
        "issue_type_id": issue.issue_type_id,
        "status_id": issue.status_id,
        "priority_id": issue.priority_id,
        "reporter_id": issue.reporter_id,
        "assignee_id": issue.assignee_id,
        "due_date": issue.due_date,
        "created_at": issue.created_at,
        "updated_at": issue.updated_at,
    }

from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.core.dependencies import get_current_user
from app.database.models import User
from app.database.session import get_db
from app.repositories.issue_repository import IssueRepository
from app.services.issue_service import IssueService
from math import ceil
from app.schemas.issue import IssuePage, IssueTransitionRequest, IssueCreate, IssueResponse, IssueCreate, IssueResponse, IssueUpdate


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
    response_model=IssuePage,
)
def list_project_issues(
    project_id: UUID,
    search: str | None = None,
    status_id: UUID | None = None,
    priority_id: UUID | None = None,
    issue_type_id: UUID | None = None,
    assignee_id: UUID | None = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    sort_by: str = Query(
        default="created_at",
        pattern="^(created_at|updated_at|issue_number|title|due_date)$",
    ),
    sort_order: str = Query(
        default="desc",
        pattern="^(asc|desc)$",
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    project = IssueRepository.get_owned_project(
        db, project_id, current_user.id
    )

    if project is None:
        raise HTTPException(
            status_code=404,
            detail="Project not found",
        )

    issues, total = IssueRepository.search_by_project(
        db=db,
        project_id=project_id,
        search=search,
        status_id=status_id,
        priority_id=priority_id,
        issue_type_id=issue_type_id,
        assignee_id=assignee_id,
        page=page,
        page_size=page_size,
        sort_by=sort_by,
        sort_order=sort_order,
    )

    items = [
        IssueService._issue_response(issue, project)
        for issue in issues
    ]

    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": ceil(total / page_size) if total else 0,
    }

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

@router.patch(
    "/issues/{issue_id}",
    response_model=IssueResponse,
)
def update_issue(
    issue_id: UUID,
    payload: IssueUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return IssueService.update_issue(
        db=db,
        issue_id=issue_id,
        current_user_id=current_user.id,
        payload=payload,
    )

@router.post(
    "/issues/{issue_id}/transitions",
    response_model=IssueResponse,
)
def transition_issue(
    issue_id: UUID,
    payload: IssueTransitionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return IssueService.transition_issue(
        db=db,
        issue_id=issue_id,
        status_id=payload.status_id,
        current_user=current_user,
    )


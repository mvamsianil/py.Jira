from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.database.models import Issue
from app.repositories.issue_repository import IssueRepository
from app.schemas.issue import IssueCreate


class IssueService:

    @staticmethod
    def create_issue(
        db: Session,
        project_id: UUID,
        current_user_id: UUID,
        payload: IssueCreate,
    ) -> dict:

        try:
            project = IssueRepository.get_owned_project(
                db, project_id, current_user_id
            )

            if project is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Project not found",
                )

            issue_type = IssueRepository.get_issue_types(
                db, payload.issue_type_id
            )

            if issue_type is None:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid issue type",
                )

            priority = IssueRepository.get_priority(
                db, payload.priority_id
            )

            if priority is None:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid priority",
                )

            if payload.assignee_id is not None:
                assignee = IssueRepository.get_user(
                    db, payload.assignee_id
                )

                if assignee is None or not assignee.is_active:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Invalid or inactive assignee",
                    )

            todo_status = IssueRepository.get_status_by_name(
                db, "To Do"
            )

            if todo_status is None:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Default issue status 'To Do' is not configured",
                )

            issue_number = IssueRepository.allocate_issue_number(
                db, project_id
            )

            if issue_number is None:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Could not allocate issue number",
                )

            issue = Issue(
                issue_number=issue_number,
                project_id=project_id,
                issue_type_id=payload.issue_type_id,
                status_id=todo_status.id,
                priority_id=payload.priority_id,
                reporter_id=current_user_id,
                assignee_id=payload.assignee_id,
                title=payload.title,
                description=payload.description,
                due_date=payload.due_date,
            )

            IssueRepository.create(db, issue)
            db.commit()
            db.refresh(issue)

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

        except HTTPException:
            db.rollback()
            raise

        except Exception:
            db.rollback()
            raise

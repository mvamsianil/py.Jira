from uuid import UUID
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from uuid import UUID
from fastapi import HTTPException
from app.database.models import User
from app.database.models import Issue
from app.repositories.issue_repository import IssueRepository
from app.schemas.issue import IssueCreate, IssueUpdate


class IssueService:

    @staticmethod
    def _issue_response(issue: Issue, project) -> dict:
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
                    status_code=404,
                    detail="Project not found",
                )

            issue_type = IssueRepository.get_issue_types(
                db, payload.issue_type_id
            )

            if issue_type is None:
                raise HTTPException(
                    status_code=400,
                    detail="Invalid issue type",
                )

            priority = IssueRepository.get_priority(
                db, payload.priority_id
            )

            if priority is None:
                raise HTTPException(
                    status_code=400,
                    detail="Invalid priority",
                )

            if payload.assignee_id is not None:
                assignee = IssueRepository.get_user(
                    db, payload.assignee_id
                )

                if assignee is None or not assignee.is_active:
                    raise HTTPException(
                        status_code=400,
                        detail="Invalid or inactive assignee",
                    )

            todo_status = IssueRepository.get_status_by_name(
                db, "To Do"
            )

            if todo_status is None:
                raise HTTPException(
                    status_code=500,
                    detail="Default issue status 'To Do' is not configured",
                )

            issue_number = IssueRepository.allocate_issue_number(
                db, project_id
            )

            if issue_number is None:
                raise HTTPException(
                    status_code=500,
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

            return IssueService._issue_response(issue, project)

        except Exception:
            db.rollback()
            raise

    @staticmethod
    def update_issue(
        db: Session,
        issue_id: UUID,
        current_user_id: UUID,
        payload: IssueUpdate,
    ) -> dict:

        try:
            issue = IssueRepository.get_by_id(db, issue_id)

            if issue is None:
                raise HTTPException(
                    status_code=404,
                    detail="Issue not found",
                )

            project = IssueRepository.get_owned_project(
                db, issue.project_id, current_user_id
            )

            if project is None:
                raise HTTPException(
                    status_code=404,
                    detail="Issue not found",
                )

            updates = payload.model_dump(exclude_unset=True)

            if not updates:
                raise HTTPException(
                    status_code=400,
                    detail="No fields provided for update",
                )

            if "issue_type_id" in updates:
                if updates["issue_type_id"] is None:
                    raise HTTPException(
                        status_code=400,
                        detail="Issue type cannot be empty",
                    )

                if IssueRepository.get_issue_types(
                    db, updates["issue_type_id"]
                ) is None:
                    raise HTTPException(
                        status_code=400,
                        detail="Invalid issue type",
                    )

            if "status_id" in updates:
                if updates["status_id"] is None:
                    raise HTTPException(
                        status_code=400,
                        detail="Status cannot be empty",
                    )

                if IssueRepository.get_status(
                    db, updates["status_id"]
                ) is None:
                    raise HTTPException(
                        status_code=400,
                        detail="Invalid status",
                    )

            if "priority_id" in updates:
                if updates["priority_id"] is None:
                    raise HTTPException(
                        status_code=400,
                        detail="Priority cannot be empty",
                    )

                if IssueRepository.get_priority(
                    db, updates["priority_id"]
                ) is None:
                    raise HTTPException(
                        status_code=400,
                        detail="Invalid priority",
                    )

            if "assignee_id" in updates and updates["assignee_id"] is not None:
                assignee = IssueRepository.get_user(
                    db, updates["assignee_id"]
                )

                if assignee is None or not assignee.is_active:
                    raise HTTPException(
                        status_code=400,
                        detail="Invalid or inactive assignee",
                    )

            for field, value in updates.items():
                setattr(issue, field, value)

            db.commit()
            db.refresh(issue)

            return IssueService._issue_response(issue, project)

        except Exception:
            db.rollback()
            raise

    @staticmethod
    def transition_issue(
        db: Session,
        issue_id: UUID,
        status_id: UUID,
        current_user: User,
    ):
        issue = IssueRepository.get_by_id(db, issue_id)

        if issue is None:
            raise HTTPException(
                status_code=404,
                detail="Issue not found",
            )

        project = IssueRepository.get_owned_project(
            db, issue.project_id, current_user.id
        )

        if project is None:
            raise HTTPException(
                status_code=404,
                detail="Project not found",
            )

        target_status = IssueRepository.get_status(db, status_id)

        if target_status is None:
            raise HTTPException(
                status_code=400,
                detail="Invalid target status",
            )

        current_status = IssueRepository.get_status(
            db, issue.status_id
        )

        allowed_transitions = {
            "To Do": ["In Progress"],
            "In Progress": ["To Do", "In Review"],
            "In Review": ["In Progress", "Done"],
            "Done": ["In Progress"],
        }

        allowed = allowed_transitions.get(
            current_status.name, []
        )

        if target_status.name not in allowed:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Transition from {current_status.name} "
                    f"to {target_status.name} is not allowed"
                ),
            )

        try:
            issue.status_id = target_status.id
            db.commit()
            db.refresh(issue)

            return IssueService._issue_response(issue, project)

        except Exception:
            db.rollback()
            raise
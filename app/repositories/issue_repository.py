from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.database.models import (
    Issue,
    IssueStatus,
    IssueType,
    Priority,
    Project,
    User,
)


class IssueRepository:

    @staticmethod
    def get_owned_project(
        db: Session,
        project_id: UUID,
        user_id: UUID,
    ) -> Project | None:
        statement = select(Project).where(
            Project.id == project_id,
            Project.owner_id == user_id,
        )
        return db.scalar(statement)

    @staticmethod
    def allocate_issue_number(
        db: Session,
        project_id: UUID,
    ) -> int | None:
        statement = (
            update(Project)
            .where(Project.id == project_id)
            .values(
                next_issue_number=Project.next_issue_number + 1
            )
            .returning(Project.next_issue_number)
        )

        next_number = db.scalar(statement)

        if next_number is None:
            return None

        return next_number - 1

    @staticmethod
    def get_issue_types(
        db: Session,
        issue_type_id: UUID,
    ) -> IssueType | None:
        return db.get(IssueType, issue_type_id)

    @staticmethod
    def get_status_by_name(
        db: Session,
        name: str,
    ) -> IssueStatus | None:
        statement = select(IssueStatus).where(
            IssueStatus.name == name
        )
        return db.scalar(statement)

    @staticmethod
    def get_status(
        db: Session,
        status_id: UUID,
    ) -> IssueStatus | None:
        return db.get(IssueStatus, status_id)

    @staticmethod
    def get_priority(
        db: Session,
        priority_id: UUID,
    ) -> Priority | None:
        return db.get(Priority, priority_id)

    @staticmethod
    def get_user(
        db: Session,
        user_id: UUID,
    ) -> User | None:
        return db.get(User, user_id)

    @staticmethod
    def create(
        db: Session,
        issue: Issue,
    ) -> Issue:
        db.add(issue)
        db.flush()
        return issue

    @staticmethod
    def get_by_id(
        db: Session,
        issue_id: UUID,
    ) -> Issue | None:
        return db.get(Issue, issue_id)

    @staticmethod
    def list_by_project(
        db: Session,
        project_id: UUID,
    ) -> list[Issue]:
        statement = (
            select(Issue)
            .where(Issue.project_id == project_id)
            .order_by(Issue.issue_number)
        )
        return list(db.scalars(statement).all())

from uuid import UUID


from sqlalchemy.orm import Session
from sqlalchemy import (
    select,
    update,
    func,
    or_,
    cast,
    String,
    asc,
    desc,
)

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
    def search_by_project(
        db: Session,
        project_id: UUID,
        search: str | None = None,
        status_id: UUID | None = None,
        priority_id: UUID | None = None,
        issue_type_id: UUID | None = None,
        assignee_id: UUID | None = None,
        page: int = 1,
        page_size: int = 20,
        sort_by: str = "created_at",
        sort_order: str = "desc",
    ) -> tuple[list[Issue], int]:

        statement = select(Issue).where(
            Issue.project_id == project_id
        )

        if status_id:
            statement = statement.where(
                Issue.status_id == status_id
            )

        if priority_id:
            statement = statement.where(
                Issue.priority_id == priority_id
            )

        if issue_type_id:
            statement = statement.where(
                Issue.issue_type_id == issue_type_id
            )

        if assignee_id:
            statement = statement.where(
                Issue.assignee_id == assignee_id
            )

        if search:
            search_term = f"%{search.strip()}%"
            statement = statement.where(
                or_(
                    Issue.title.ilike(search_term),
                    cast(Issue.issue_number, String).ilike(search_term),
                )
            )

        count_statement = select(func.count()).select_from(
            statement.order_by(None).subquery()
        )

        total = db.scalar(count_statement) or 0

        sort_columns = {
            "created_at": Issue.created_at,
            "updated_at": Issue.updated_at,
            "issue_number": Issue.issue_number,
            "title": Issue.title,
            "due_date": Issue.due_date,
        }

        sort_column = sort_columns[sort_by]

        ordering = (
            desc(sort_column)
            if sort_order == "desc"
            else asc(sort_column)
        )

        statement = (
            statement
            .order_by(ordering, Issue.id)
            .offset((page - 1) * page_size)
            .limit(page_size)
        )

        issues = list(db.scalars(statement).all())

        return issues, total

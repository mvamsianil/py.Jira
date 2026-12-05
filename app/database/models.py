import uuid
from datetime import date, datetime, timezone

from sqlalchemy import (
    String,
    Text,
    Boolean,
    Integer,
    DateTime,
    Date,
    ForeignKey,
    UniqueConstraint,
    Index,
    Uuid
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


def utc_now():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    username: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(200), nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now,
        onupdate=utc_now, nullable=False
    )

    projects_owned: Mapped[list["Project"]] = relationship(
        back_populates="owner"
    )
    reported_issues: Mapped[list["Issue"]] = relationship(
        back_populates="reporter",
        foreign_keys="Issue.reporter_id"
    )
    assigned_issues: Mapped[list["Issue"]] = relationship(
        back_populates="assignee",
        foreign_keys="Issue.assignee_id"
    )


class Project(Base):
    __tablename__ = "projects"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    project_key: Mapped[str] = mapped_column(
        String(20), unique=True, nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    next_issue_number: Mapped[int] = mapped_column(
        Integer,
        default=1,
        server_default="1",
        nullable=False
    )
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    owner_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id"),
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now,
        onupdate=utc_now, nullable=False
    )

    owner: Mapped["User"] = relationship(back_populates="projects_owned")
    issues: Mapped[list["Issue"]] = relationship(back_populates="project")


class IssueType(Base):
    __tablename__ = "issue_types"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    issues: Mapped[list["Issue"]] = relationship(back_populates="issue_type")


class IssueStatus(Base):
    __tablename__ = "issue_statuses"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    category: Mapped[str] = mapped_column(String(30), nullable=False)

    issues: Mapped[list["Issue"]] = relationship(back_populates="status")


class Priority(Base):
    __tablename__ = "priorities"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    rank: Mapped[int] = mapped_column(Integer, unique=True, nullable=False)

    issues: Mapped[list["Issue"]] = relationship(back_populates="priority")


class Issue(Base):
    __tablename__ = "issues"

    __table_args__ = (
        UniqueConstraint(
            "project_id", "issue_number",
            name="uq_issue_project_number"
        ),
        Index("ix_issues_project_status", "project_id", "status_id"),
        Index("ix_issues_assignee", "assignee_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4
    )

    issue_number: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    project_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("projects.id"), nullable=False
    )
    issue_type_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("issue_types.id"), nullable=False
    )
    status_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("issue_statuses.id"), nullable=False
    )
    priority_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("priorities.id"), nullable=False
    )
    reporter_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    assignee_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id"), nullable=True
    )

    due_date: Mapped[date | None] = mapped_column(Date, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now,
        onupdate=utc_now, nullable=False
    )

    project: Mapped["Project"] = relationship(back_populates="issues")
    issue_type: Mapped["IssueType"] = relationship(back_populates="issues")
    status: Mapped["IssueStatus"] = relationship(back_populates="issues")
    priority: Mapped["Priority"] = relationship(back_populates="issues")

    reporter: Mapped["User"] = relationship(
        back_populates="reported_issues",
        foreign_keys=[reporter_id]
    )
    assignee: Mapped["User | None"] = relationship(
        back_populates="assigned_issues",
        foreign_keys=[assignee_id]
    )


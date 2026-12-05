from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class IssueCreate(BaseModel):
    title: str = Field(min_length=3, max_length=255)
    description: str | None = None

    issue_type_id: UUID
    priority_id: UUID

    assignee_id: UUID | None = None
    due_date: date | None = None


class IssueUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=255)
    description: str | None = None
    issue_type_id: UUID | None = None
    priority_id: UUID | None = None
    assignee_id: UUID | None = None
    due_date: date | None = None


class IssueResponse(BaseModel):
    id: UUID
    issue_number: int
    issue_key: str
    title: str
    description: str | None
    project_id: UUID
    issue_type_id: UUID
    status_id: UUID
    priority_id: UUID
    reporter_id: UUID
    assignee_id: UUID | None
    due_date: date | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class IssuePage(BaseModel):
    items: list[IssueResponse]
    total: int
    page: int
    page_size: int
    total_pages: int

class IssueTransitionRequest(BaseModel):
    status_id: UUID
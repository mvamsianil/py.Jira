from uuid import UUID

from pydantic import BaseModel, ConfigDict


class IssueTypeResponse(BaseModel):
    id: UUID
    name: str
    description: str | None

    model_config = ConfigDict(from_attributes=True)


class IssueStatusResponse(BaseModel):
    id: UUID
    name: str
    category: str

    model_config = ConfigDict(from_attributes=True)


class PriorityResponse(BaseModel):
    id: UUID
    name: str
    rank: int

    model_config = ConfigDict(from_attributes=True)

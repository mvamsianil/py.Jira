from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ProjectCreate(BaseModel):
    project_key: str = Field(min_length=2, max_length=20)
    name: str = Field(min_length=2, max_length=200)
    description: str | None = None

    @field_validator("project_key")
    @classmethod
    def normalize_project_key(cls, value: str) -> str:
        value = value.strip().upper()

        if not value.replace("_", "").isalnum():
            raise ValueError(
                "Project key must contain only letters, numbers or underscores"
            )

        if not value[0].isalpha():
            raise ValueError("Project key must start with a letter")

        return value


class ProjectUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=200)
    description: str | None = None


class ProjectResponse(BaseModel):
    id: UUID
    project_key: str
    name: str
    description: str | None
    owner_id: UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

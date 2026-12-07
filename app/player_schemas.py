from pydantic import BaseModel, Field, ValidationInfo, field_validator

from app.player_avatars import avatar_url, normalize_avatar


class PlayerResponse(BaseModel):
    id: int
    name: str
    avatar: str | None = None

    model_config = {"from_attributes": True}

    @field_validator("avatar")
    @classmethod
    def render_avatar_url(
        cls,
        value: str | None,
        info: ValidationInfo,
    ) -> str | None:
        return avatar_url(info.data["id"], value)


class PlayerCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    avatar: str | None = None

    @field_validator("avatar")
    @classmethod
    def normalize_avatar_value(cls, value: str | None) -> str | None:
        return normalize_avatar(value)


class PlayerUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    avatar: str | None = None

    @field_validator("avatar")
    @classmethod
    def normalize_avatar_value(cls, value: str | None) -> str | None:
        return normalize_avatar(value)

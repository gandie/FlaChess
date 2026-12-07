from pydantic import BaseModel, Field, ValidationInfo, field_validator

from app.player_avatars import avatar_url


class PlayerSummary(BaseModel):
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


class TournamentParticipantRegistration(BaseModel):
    player_id: int = Field(gt=0)


class TournamentParticipantSummary(BaseModel):
    registration_id: int
    player_id: int
    player_name: str
    player_avatar: str | None = None

    model_config = {"from_attributes": True}

    @field_validator("player_avatar")
    @classmethod
    def render_avatar_url(
        cls,
        value: str | None,
        info: ValidationInfo,
    ) -> str | None:
        return avatar_url(info.data["player_id"], value)

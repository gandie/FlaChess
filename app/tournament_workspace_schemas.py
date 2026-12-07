from datetime import datetime

from pydantic import BaseModel, ValidationInfo, field_validator

from app.models import (
    SectionLifecycle,
    TournamentLifecycle,
    TournamentPhaseFormat,
)
from app.player_avatars import avatar_url


class WorkspaceParticipant(BaseModel):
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


class WorkspaceSectionParticipant(BaseModel):
    id: int
    registration_id: int
    player_id: int
    player_name: str
    player_avatar: str | None = None
    rating: int | None
    rating_source: str | None
    source_section_id: int | None
    source_section_name: str | None
    source_rank: int | None
    seed_position: int | None
    is_withdrawn: bool

    model_config = {"from_attributes": True}

    @field_validator("player_avatar")
    @classmethod
    def render_avatar_url(
        cls,
        value: str | None,
        info: ValidationInfo,
    ) -> str | None:
        return avatar_url(info.data["player_id"], value)


class WorkspaceTiebreak(BaseModel):
    id: int
    code: str
    sequence: int
    parameter: str | None
    is_active: bool
    supported: bool


class WorkspaceSection(BaseModel):
    id: int
    phase_id: int
    name: str
    sequence: int
    lifecycle: SectionLifecycle
    tie_break_locked_at: datetime | None
    planned_round_count: int | None
    participants: list[WorkspaceSectionParticipant]
    tiebreaks: list[WorkspaceTiebreak]

    model_config = {"from_attributes": True}


class WorkspacePhase(BaseModel):
    id: int
    sequence: int
    format: TournamentPhaseFormat
    sections: list[WorkspaceSection]

    model_config = {"from_attributes": True}


class TournamentReadiness(BaseModel):
    can_activate: bool
    blocking_issues: list[str]
    setup_warnings: list[str]


class TournamentWorkspaceResponse(BaseModel):
    id: int
    name: str
    lifecycle: TournamentLifecycle
    participants: list[WorkspaceParticipant]
    phases: list[WorkspacePhase]
    supported_tiebreak_codes: list[str]
    readiness: TournamentReadiness

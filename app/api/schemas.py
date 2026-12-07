from typing import Literal
from pydantic import BaseModel, Field

NarrationStyle = Literal["formal", "humoristico", "tecnico"]

# Modelos de entrada

class MatchRequest(BaseModel):
    match_id: int = Field(
        gt=0,
        description="ID da partida na StatsBomb",
        examples=[8658]
    )

class PlayerRequest(MatchRequest):
    player_id: int = Field(
        gt=0,
        description="ID do jogador na partida",
        examples=[3009]
    )

class NarrationRequest(MatchRequest):
    style: NarrationStyle = "formal"


# Modelos de saída
class MatchSummaryResponse(BaseModel):
    match_id: int
    summary: str = Field(min_length=1)

class NarrationResponse(BaseModel):
    match_id: int
    style: NarrationStyle
    narration: str = Field(min_length=1)

class PlayerProfileResponse(BaseModel):
    player_id: int
    player: str
    team: str
    minutes_played: int = Field(ge=0, le=120)
    passes: int = Field(ge=0)
    completed_passes: int = Field(ge=0)
    pass_accuracy: float = Field(ge=0, le=100)
    shots: int = Field(ge=0)
    goals: int = Field(ge=0)
    assists: int = Field(ge=0)
    tackles: int = Field(ge=0)
    interceptions: int = Field(ge=0)
    yellow_cards: int = Field(ge=0)
    red_cards: int = Field(ge=0)
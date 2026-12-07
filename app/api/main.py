from typing import Annotated
from fastapi import FastAPI, HTTPException, Query
from app.api.schemas import (MatchRequest, PlayerRequest, NarrationRequest, MatchSummaryResponse, PlayerProfileResponse, NarrationResponse)
from app.core.analytics import get_player_profile
from app.core.llm import summarize_match, narrate_match

app = FastAPI(
    title="Football Match Analytics API",
    description=(
        "API de análise de partidas de futebol utilizando "
        "dados da StatsBomb e inteligência artificial generativa."
    ),
    version="1.0.0"
)

@app.get("/", tags=["Informações"])
def root():
    return {
        "application": "Football Match Analytics API",
        "status": "online",
        "documentation": "/docs"
    }

@app.get(
    "/match_summary",
    response_model=MatchSummaryResponse,
    tags=["Partidas"],
    summary="Gerar resumo da partida"
)
def match_summary(
    request: Annotated[MatchRequest, Query()]
):
    try:
        summary = summarize_match(request.match_id)

        return {
            "match_id": request.match_id,
            "summary": summary
        }

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail="Não foi possível gerar o resumo da partida."
        ) from exc

@app.get(
    "/player_profile",
    response_model=PlayerProfileResponse,
    tags=["Jogadores"],
    summary="Consultar perfil de jogador"
)
def player_profile(
    request: Annotated[PlayerRequest, Query()]
):
    try:
        return get_player_profile(
            request.match_id,
            request.player_id
        )

    except ValueError as exc:
        if str(exc) == "Jogador não encontrado nesta partida.":
            raise HTTPException(
                status_code=404,
                detail="Jogador não encontrado nesta partida."
            ) from exc

        raise HTTPException(
            status_code=502,
            detail="Não foi possível processar os dados da partida."
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail="Não foi possível consultar o perfil do jogador."
        ) from exc

@app.get(
    "/match_narration",
    response_model=NarrationResponse,
    tags=["Partidas"],
    summary="Gerar narração personalizada"
)
def match_narration(
    request: Annotated[NarrationRequest, Query()]
):
    try:
        narration = narrate_match(
            request.match_id,
            request.style
        )

        return {
            "match_id": request.match_id,
            "style": request.style,
            "narration": narration
        }

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail="Não foi possível gerar a narração da partida."
        ) from exc
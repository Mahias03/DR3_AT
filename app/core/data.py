from functools import lru_cache

import pandas as pd
from statsbombpy import sb

import warnings
from statsbombpy.api_client import NoAuthWarning

warnings.filterwarnings("ignore", category=NoAuthWarning)

@lru_cache(maxsize=1)
def get_competitions() -> pd.DataFrame:
    """Retorna as competições disponíveis."""
    return sb.competitions()


@lru_cache(maxsize=32)
def get_matches(competition_id: int, season_id: int) -> pd.DataFrame:
    """Retorna as partidas de uma competição e temporada."""
    return sb.matches(
        competition_id=competition_id,
        season_id=season_id
    )


@lru_cache(maxsize=32)
def get_events(match_id: int) -> pd.DataFrame:
    """Retorna os eventos de uma partida em ordem cronológica."""
    if match_id <= 0:
        raise ValueError("O ID da partida deve ser positivo.")

    events = sb.events(match_id=match_id)

    if events.empty:
        raise ValueError("Nenhum evento encontrado para esta partida.")

    return events.sort_values("index").reset_index(drop=True)


@lru_cache(maxsize=32)
def get_lineups(match_id: int) -> dict[str, pd.DataFrame]:
    """Retorna as escalações das equipes."""
    return sb.lineups(match_id=match_id)
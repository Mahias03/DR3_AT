import unicodedata
from typing import Literal
from langchain.tools import tool
from app.core.data import get_events
from app.core.analytics import (get_key_events, get_player_stats, get_player_profile, compare_players)

def normalize_name(name: str) -> str:
    """Normaliza nomes para facilitar a pesquisa."""

    return "".join(
        char for char in unicodedata.normalize("NFD", name.lower())
        if not unicodedata.combining(char)
    ).strip()


def find_player_id(match_id: int, name: str) -> int:
    """Localiza um jogador pelo nome completo ou parcial."""

    stats = get_player_stats(match_id)

    normalized = normalize_name(name)

    if not normalized:
        raise ValueError("Informe o nome do jogador.")

    names = stats["player"].apply(normalize_name)

    matches = stats[names == normalized]

    if matches.empty:
        matches = stats[
            names.str.contains(normalized, regex=False)
        ]

    if matches.empty:
        raise ValueError(f"Jogador '{name}' não encontrado.")

    if len(matches) > 1:
        options = ", ".join(matches["player"].tolist())

        raise ValueError(
            f"Nome ambíguo. Jogadores encontrados: {options}"
        )

    return int(matches.iloc[0]["player_id"])


def create_match_tools(match_id: int):
    """Cria ferramentas vinculadas à partida selecionada."""

    @tool
    def consultar_eventos(
        evento: Literal[
            "Todos", "Gol", "Gol contra", "Finalização",
            "Assistência", "Cartão", "Substituição"
        ] = "Todos",
        periodo: int = 0
    ) -> list:
        """Consulta eventos da partida.
        Periodo 0 significa todos os períodos.
        Periodos 1 e 2 são primeiro e segundo tempos.
        Periodos 3 e 4 correspondem à prorrogação.
        """

        if periodo not in [0, 1, 2, 3, 4]:
            raise ValueError("Período inválido. Utilize valores de 0 a 4.")

        events = get_key_events(match_id)

        if evento == "Gol":
            events = events[
                events["event"].isin(["Gol", "Gol contra"])
            ]

        elif evento == "Finalização":
            events = events[
                events["event"].isin(["Finalização", "Gol"])
            ]

        elif evento != "Todos":
            events = events[events["event"] == evento]

        if periodo != 0:
            events = events[events["period"] == periodo]

        return events.to_dict(orient="records")

    @tool
    def ranking_jogadores(
        metrica: Literal[
            "passes", "finalizacoes", "gols",
            "assistencias"
        ],
        periodo: int = 0
    ) -> list:
        """Retorna os jogadores ordenados pela métrica.
        Periodo 0 representa a partida inteira.
        Periodos 1 a 4 representam os tempos da partida.
        """

        if periodo not in [0, 1, 2, 3, 4]:
            raise ValueError("Período inválido. Utilize valores de 0 a 4.")

        events = get_events(match_id)
        events = events[events["period"].isin([1, 2, 3, 4])]

        if periodo != 0:
            events = events[events["period"] == periodo]

        if metrica == "passes":
            selected = events[events["type"] == "Pass"]

        elif metrica == "finalizacoes":
            selected = events[events["type"] == "Shot"]

        elif metrica == "gols":
            selected = events[
                (events["type"] == "Shot")
                & (events["shot_outcome"] == "Goal")
            ] if "shot_outcome" in events else events.iloc[0:0]

        else:
            selected = events[
                (events["type"] == "Pass")
                & (events["pass_goal_assist"] == True)
            ] if "pass_goal_assist" in events else events.iloc[0:0]

        ranking = (
            selected.groupby(["player_id", "player", "team"])
            .size()
            .reset_index(name="total")
            .sort_values("total", ascending=False)
        )

        return ranking.to_dict(orient="records")

    @tool
    def consultar_jogador(nome: str) -> dict:
        """Consulta as estatísticas de um jogador pelo nome."""

        try:
            player_id = find_player_id(match_id, nome)

            return get_player_profile(match_id, player_id)

        except ValueError as exc:
            return {"erro": str(exc)}

    @tool
    def comparar_jogadores(
        jogador_1: str,
        jogador_2: str
    ) -> list | dict:
        """Compara as estatísticas de dois jogadores pelo nome."""

        try:
            id_1 = find_player_id(match_id, jogador_1)
            id_2 = find_player_id(match_id, jogador_2)

            comparison = compare_players(
                match_id, id_1, id_2
            )

            return comparison.to_dict(orient="records")

        except ValueError as exc:
            return {"erro": str(exc)}

    return [
        consultar_eventos,
        ranking_jogadores,
        consultar_jogador,
        comparar_jogadores
    ]
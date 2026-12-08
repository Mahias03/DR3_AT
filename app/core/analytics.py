import pandas as pd

from app.core.data import get_events, get_lineups

def find_own_goal_author(events, row):
    """Identifica o autor de um gol contra."""

    candidates = events[
        (events["type"] == "Own Goal Against")
        & (events["period"] == row.period)
        & (events["team"] != row.team)
    ]

    related = getattr(row, "related_events", None)

    if isinstance(related, list):
        linked = candidates[candidates["id"].isin(related)]

        if not linked.empty:
            candidates = linked
        else:
            candidates = candidates[
                (candidates["minute"] == row.minute)
                & (candidates["second"] == row.second)
            ]

    else:
        candidates = candidates[
            (candidates["minute"] == row.minute)
            & (candidates["second"] == row.second)
        ]

    authors = candidates["player"].dropna().unique()

    return str(authors[0]) if len(authors) == 1 else ""

def get_key_events(match_id: int) -> pd.DataFrame:
    """Identifica os principais eventos de uma partida."""

    events = get_events(match_id)
    records = []

    for row in events.itertuples(index=False):

        # Desconsidera disputas de pênaltis após a partida
        if row.period == 5:
            continue

        event = None
        detail = ""
        player_name = row.player if pd.notna(row.player) else ""

        if row.type == "Shot":
            outcome = getattr(row, "shot_outcome", "")

            if outcome == "Goal":
                event = "Gol"
            else:
                event = "Finalização"

            detail = outcome

        elif row.type == "Own Goal For":
            event = "Gol contra"
            player_name = find_own_goal_author(events, row)

            detail = (
                f"Gol contra de {player_name} a favor de {row.team}"
                if player_name else "Gol contra a favor da equipe"
            )

        elif row.type == "Pass":
            assist = getattr(row, "pass_goal_assist", False)

            if pd.notna(assist) and assist == True:
                event = "Assistência"
                detail = getattr(row, "pass_recipient", "")

        elif row.type in ["Foul Committed", "Bad Behaviour"]:
            card = getattr(row, "foul_committed_card", None)

            if pd.isna(card):
                card = getattr(row, "bad_behaviour_card", None)

            if pd.notna(card):
                event = "Cartão"
                detail = card

        elif row.type == "Substitution":
            event = "Substituição"
            replacement = getattr(
                row, "substitution_replacement", ""
            )
            detail = f"Sai: {player_name} | Entra: {replacement if pd.notna(replacement) else 'Não identificado'}"

        if event is not None:
            records.append({
                "period": row.period,
                "minute": row.minute,
                "second": row.second,
                "team": row.team,
                "player": player_name,
                "event": event,
                "detail": detail if pd.notna(detail) else ""
            })

    return pd.DataFrame(
        records,
        columns=[
            "period", "minute", "second", "team",
            "player", "event", "detail"
        ]
    )

def get_minutes_played(events: pd.DataFrame) -> dict:
    """Calcula os minutos regulamentares jogados."""

    period_limits = {1: 45, 2: 90, 3: 105, 4: 120}

    events = events[events["period"].isin(period_limits)]

    duration = period_limits[int(events["period"].max())]

    starts = {}
    ends = {}

    # Identifica os jogadores titulares
    for row in events[events["type"] == "Starting XI"].itertuples():
        for item in row.tactics["lineup"]:
            player_id = item["player"]["id"]
            starts[player_id] = 0

    if not starts:
        raise ValueError("Escalações iniciais não encontradas.")

    for row in events.itertuples(index=False):

        minute = min(row.minute, period_limits[row.period])

        # Identifica a entrada e a saída dos jogadores
        if row.type == "Substitution":
            ends[int(row.player_id)] = minute

            replacement = getattr(
                row, "substitution_replacement_id", None
            )

            if pd.notna(replacement):
                starts[int(replacement)] = minute

        # Identifica jogadores expulsos
        elif row.type in ["Foul Committed", "Bad Behaviour"]:
            card = getattr(row, "foul_committed_card", None)

            if pd.isna(card):
                card = getattr(row, "bad_behaviour_card", None)

            if card in ["Red Card", "Second Yellow"]:
                if pd.notna(row.player_id):
                    ends[int(row.player_id)] = minute

    return {
        player_id: max(0, ends.get(player_id, duration) - start)
        for player_id, start in starts.items()
    }

def get_player_stats(match_id: int) -> pd.DataFrame:
    """Calcula as estatísticas dos jogadores da partida."""

    events = get_events(match_id)
    lineups = get_lineups(match_id)

    minutes = get_minutes_played(events)

    events = events[events["period"] != 5]

    records = []

    for team, lineup in lineups.items():

        for player in lineup.itertuples(index=False):

            player_id = int(player.player_id)

            player_events = events[
                events["player_id"] == player_id
            ]

            passes = player_events[
                player_events["type"] == "Pass"
            ]

            shots = player_events[
                player_events["type"] == "Shot"
            ]

            duels = player_events[
                player_events["type"] == "Duel"
            ]

            def column(df, name):
                return df.get(
                    name,
                    pd.Series(index=df.index, dtype=object)
                )

            completed_passes = int(
                column(passes, "pass_outcome").isna().sum()
            )

            goals = int(
                column(shots, "shot_outcome").eq("Goal").sum()
            )

            assists = int(
                column(passes, "pass_goal_assist").eq(True).sum()
            )

            tackles = int(
                column(duels, "duel_type").eq("Tackle").sum()
            )

            interceptions = int(
                player_events["type"].eq("Interception").sum()
            )

            cards = column(
                player_events, "foul_committed_card"
            ).combine_first(
                column(player_events, "bad_behaviour_card")
            )

            accuracy = (
                round(completed_passes / len(passes) * 100, 2)
                if len(passes) > 0 else 0.0
            )

            records.append({
                "player_id": player_id,
                "player": player.player_name,
                "team": team,
                "minutes_played": minutes.get(player_id, 0),
                "passes": len(passes),
                "completed_passes": completed_passes,
                "pass_accuracy": accuracy,
                "shots": len(shots),
                "goals": goals,
                "assists": assists,
                "tackles": tackles,
                "interceptions": interceptions,
                "yellow_cards": int(cards.eq("Yellow Card").sum()),
                "red_cards": int(
                    cards.isin(["Red Card", "Second Yellow"]).sum()
                )
            })

    return pd.DataFrame(records)

def get_player_profile(match_id: int, player_id: int) -> dict:
    """Retorna o perfil individual de um jogador."""

    stats = get_player_stats(match_id)

    player = stats[stats["player_id"] == player_id]

    if player.empty:
        raise ValueError("Jogador não encontrado nesta partida.")

    return player.to_dict(orient="records")[0]

def compare_players(
    match_id: int,
    player_id_1: int,
    player_id_2: int
) -> pd.DataFrame:
    """Compara as estatísticas de dois jogadores."""

    if player_id_1 == player_id_2:
        raise ValueError("Selecione dois jogadores diferentes.")

    stats = get_player_stats(match_id)

    player_ids = [player_id_1, player_id_2]

    for player_id in player_ids:
        if player_id not in stats["player_id"].values:
            raise ValueError(
                f"Jogador {player_id} não encontrado na partida."
            )

    comparison = (
        stats.set_index("player_id", drop=False)
        .loc[player_ids]
        .reset_index(drop=True)
    )

    return comparison
import pytest

from app.core.data import get_events
from app.core.analytics import (
    get_key_events,
    get_player_stats,
    get_player_profile,
    compare_players
)


MATCH_ID = 8658


@pytest.fixture(scope="module")
def stats():
    return get_player_stats(MATCH_ID)


def test_get_events():
    events = get_events(MATCH_ID)

    assert not events.empty
    assert events["index"].is_monotonic_increasing


def test_match_score():
    events = get_key_events(MATCH_ID)

    goals = events[
        events["event"].isin(["Gol", "Gol contra"])
    ]

    score = goals.groupby("team").size().to_dict()

    assert score["France"] == 4
    assert score["Croatia"] == 2


def test_player_statistics(stats):
    assert stats["goals"].sum() == 5
    assert stats["assists"].sum() == 2
    assert stats["shots"].sum() == 23
    assert stats["yellow_cards"].sum() == 2

    assert (
        stats["completed_passes"] <= stats["passes"]
    ).all()


def test_minutes_played(stats):
    minutes = stats.set_index("player_id")["minutes_played"]

    assert minutes[3961] == 54  # Kante
    assert minutes[5737] == 36  # Nzonzi
    assert minutes[3604] == 80  # Giroud
    assert minutes[2948] == 10  # Fekir

    assert stats.groupby("team")["minutes_played"].sum().eq(990).all()


def test_player_profile():
    profile = get_player_profile(MATCH_ID, 3009)

    assert profile["goals"] == 1
    assert profile["passes"] == 16
    assert profile["minutes_played"] == 90


def test_compare_players():
    comparison = compare_players(MATCH_ID, 3009, 20004)

    assert len(comparison) == 2
    assert comparison["player_id"].tolist() == [3009, 20004]


def test_compare_same_player():
    with pytest.raises(ValueError):
        compare_players(MATCH_ID, 3009, 3009)


def test_invalid_player():
    with pytest.raises(ValueError):
        get_player_profile(MATCH_ID, -1)


def test_invalid_match():
    with pytest.raises(ValueError):
        get_events(-1)

@pytest.mark.parametrize(
    "match_id, author, team",
    [
        (8658, "Mario Mandžukić", "France"),
        (8650, "Fernando Luiz Roza", "Belgium")
    ]
)
def test_own_goal_author(match_id, author, team):
    events = get_key_events(match_id)
    own_goals = events[events["event"] == "Gol contra"]

    assert len(own_goals) == 1
    assert own_goals.iloc[0]["player"] == author
    assert own_goals.iloc[0]["team"] == team


def test_substitution_details():
    events = get_key_events(8658)
    substitutions = events[events["event"] == "Substituição"]

    assert len(substitutions) == 5
    assert substitutions["detail"].str.contains("Sai:").all()
    assert substitutions["detail"].str.contains("Entra:").all()
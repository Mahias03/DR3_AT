import pytest

from fastapi.testclient import TestClient
from app.api import main as api


client = TestClient(api.app)


def test_root():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "online"


def test_match_summary(monkeypatch):
    monkeypatch.setattr(
        api,
        "summarize_match",
        lambda match_id: "França venceu a Croácia por 4 a 2."
    )

    response = client.get(
        "/match_summary",
        params={"match_id": 8658}
    )

    assert response.status_code == 200
    assert response.json()["match_id"] == 8658
    assert response.json()["summary"]


def test_player_profile(monkeypatch):
    profile = {
        "player_id": 3009,
        "player": "Kylian Mbappé Lottin",
        "team": "France",
        "minutes_played": 90,
        "passes": 16,
        "completed_passes": 8,
        "pass_accuracy": 50.0,
        "shots": 2,
        "goals": 1,
        "assists": 0,
        "tackles": 1,
        "interceptions": 0,
        "yellow_cards": 0,
        "red_cards": 0
    }

    monkeypatch.setattr(
        api,
        "get_player_profile",
        lambda match_id, player_id: profile
    )

    response = client.get(
        "/player_profile",
        params={"match_id": 8658, "player_id": 3009}
    )

    assert response.status_code == 200
    assert response.json() == profile


@pytest.mark.parametrize(
    "style", ["formal", "humoristico", "tecnico"]
)
def test_match_narration(monkeypatch, style):
    monkeypatch.setattr(
        api,
        "narrate_match",
        lambda match_id, style: f"Narração {style}"
    )

    response = client.get(
        "/match_narration",
        params={"match_id": 8658, "style": style}
    )

    assert response.status_code == 200
    assert response.json()["style"] == style
    assert response.json()["narration"] == f"Narração {style}"


@pytest.mark.parametrize(
    "endpoint, params",
    [
        ("/match_summary", {"match_id": -1}),
        (
            "/player_profile",
            {"match_id": 8658, "player_id": -1}
        ),
        (
            "/match_narration",
            {"match_id": 8658, "style": "inexistente"}
        )
    ]
)
def test_invalid_parameters(endpoint, params):
    response = client.get(endpoint, params=params)

    assert response.status_code == 422


def test_player_not_found(monkeypatch):
    def invalid_player(*args):
        raise ValueError(
            "Jogador não encontrado nesta partida."
        )

    monkeypatch.setattr(
        api, "get_player_profile", invalid_player
    )

    response = client.get(
        "/player_profile",
        params={"match_id": 8658, "player_id": 999999}
    )

    assert response.status_code == 404


@pytest.mark.parametrize(
    "endpoint, function_name",
    [
        ("/match_summary", "summarize_match"),
        ("/match_narration", "narrate_match")
    ]
)
def test_external_service_error(
    monkeypatch, endpoint, function_name
):
    def unavailable(*args):
        raise RuntimeError("Serviço indisponível.")

    monkeypatch.setattr(
        api, function_name, unavailable
    )

    response = client.get(
        endpoint,
        params={"match_id": 8658}
    )

    assert response.status_code == 502
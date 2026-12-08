from types import SimpleNamespace

import pytest

from app.agent.tools import create_match_tools
from app.agent import react_agent


MATCH_ID = 8658


@pytest.fixture(scope="module")
def tools():
    return {tool.name: tool for tool in create_match_tools(MATCH_ID)}


def test_consultar_gols(tools):
    result = tools["consultar_eventos"].invoke({"evento": "Gol"})

    assert len(result) == 6
    assert sum(row["event"] == "Gol contra" for row in result) == 1


def test_ranking_passes(tools):
    result = tools["ranking_jogadores"].invoke({"metrica": "passes"})

    assert result[0]["player"] == "Marcelo Brozović"
    assert result[0]["total"] == 99


def test_ranking_primeiro_tempo(tools):
    result = tools["ranking_jogadores"].invoke({"metrica": "finalizacoes", "periodo": 1})

    maximum = max(row["total"] for row in result)

    leaders = {
        row["player"]
        for row in result
        if row["total"] == maximum
    }

    assert maximum == 2
    assert leaders == {"Ivan Perišić", "Domagoj Vida"}


def test_consultar_jogador(tools):
    result = tools["consultar_jogador"].invoke({"nome": "Mbappe"})

    assert result["player_id"] == 3009
    assert result["goals"] == 1
    assert result["passes"] == 16


def test_comparar_jogadores(tools):
    result = tools["comparar_jogadores"].invoke({"jogador_1": "Mbappe", "jogador_2": "Pogba"})

    assert len(result) == 2
    assert result[0]["passes"] == 16
    assert result[1]["passes"] == 34


def test_jogador_inexistente(tools):
    result = tools["consultar_jogador"].invoke({"nome": "Jogador Inexistente"})

    assert "erro" in result


def test_periodo_invalido(tools):
    with pytest.raises(ValueError):
        tools["ranking_jogadores"].invoke({"metrica": "passes", "periodo": 9})


def test_schema_periodo(tools):
    schema = tools["ranking_jogadores"].args_schema.model_json_schema()

    periodo = schema["properties"]["periodo"]

    assert periodo["type"] == "integer"
    assert "enum" not in periodo


def test_agent_response(monkeypatch):
    messages = [
        SimpleNamespace(type="tool", name="ranking_jogadores"),
        SimpleNamespace(type="tool", name="comparar_jogadores"),
        SimpleNamespace(type="ai", content="Comparação realizada.")
    ]

    fake_agent = SimpleNamespace(invoke=lambda *args, **kwargs: {"messages": messages})

    monkeypatch.setattr(react_agent, "create_match_agent", lambda match_id: fake_agent)

    result = react_agent.ask_match(MATCH_ID, "Compare os jogadores.")

    assert result["answer"] == "Comparação realizada."
    assert result["tools_used"] == ["ranking_jogadores", "comparar_jogadores"]


def test_empty_question():
    with pytest.raises(ValueError):
        react_agent.ask_match(MATCH_ID, "")


def test_empty_answer(monkeypatch):
    messages = [SimpleNamespace(type="ai", content="")]

    fake_agent = SimpleNamespace(invoke=lambda *args, **kwargs: {"messages": messages})

    monkeypatch.setattr(react_agent, "create_match_agent", lambda match_id: fake_agent)

    with pytest.raises(RuntimeError):
        react_agent.ask_match(MATCH_ID, "Quem marcou gols?")


def test_invalid_match():
    with pytest.raises(ValueError):
        react_agent.create_match_agent(-1)
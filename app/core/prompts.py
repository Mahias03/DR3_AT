from app.core.data import get_lineups
from app.core.analytics import get_key_events


def build_match_context(match_id: int) -> str:
    """Transforma os dados da partida em contexto textual."""

    events = get_key_events(match_id)
    teams = list(get_lineups(match_id).keys())

    goals = events[
        events["event"].isin(["Gol", "Gol contra"])
    ]

    score = goals.groupby("team").size().to_dict()

    scoreboard = " x ".join(
        f"{team} {score.get(team, 0)}"
        for team in teams
    )

    event_text = events.to_string(index=False)

    return f"""
ID da partida: {match_id}
Equipes: {" e ".join(teams)}
Placar: {scoreboard}

Principais eventos da partida:

{event_text}
""".strip()


def build_summary_prompt(context: str) -> str:
    """Constrói o prompt de sumarização da partida."""

    return f"""
Atue como um analista profissional de futebol.

Elabore um resumo da partida com base exclusivamente
nos dados apresentados abaixo.

Instruções:
- Escreva em português brasileiro.
- Informe o placar e o resultado da partida.
- Destaque os gols e os principais acontecimentos.
- Identifique os jogadores que se destacaram.
- Apresente os acontecimentos em ordem cronológica.
- Seja objetivo, claro e informativo.
- Utilize entre 150 e 250 palavras.
- Não invente informações ausentes nos dados.
- Considere gols contra como gols da equipe beneficiada.
- Não confunda finalizações com gols.
- Caso uma informação não esteja disponível, não a invente.
- Em gols contra, a coluna team representa a equipe beneficiada,
  enquanto player representa o autor do gol contra, quando identificado.
- Nas substituições, respeite explicitamente as indicações de quem sai
  e de quem entra.
- Não invente causas, estratégias, intenções ou características das jogadas.
- Não confunda eventos consecutivos como se fossem uma única ação.
- Mencione apenas os minutos dos acontecimentos, sem citar os segundos.
- Utilize os minutos registrados nos dados, sem arredondamentos.
- Evite repetir expressões temporais desnecessariamente.
- Agrupe acontecimentos secundários para manter a fluidez do texto.
- Priorize uma narrativa natural, evitando uma enumeração mecânica dos eventos.
- Preserve a ordem cronológica dos acontecimentos.
- Não mencione o ID da partida no texto gerado.
- Comece diretamente pelo conteúdo, sem se apresentar como analista.
- Traduza os nomes das seleções para português quando houver tradução conhecida.
- Preserve os nomes próprios dos jogadores.
- Selecione apenas os acontecimentos mais relevantes.
- Não enumere todos os eventos disponíveis.
- Respeite o limite de 250 palavras.
- Revise a gramática e evite expressões redundantes.

DADOS DA PARTIDA:

{context}
""".strip()

NARRATION_STYLES = {
    "formal": (
        "Atue como um narrador esportivo profissional. "
        "Utilize linguagem formal, jornalística e objetiva."
    ),
    "humoristico": (
        "Atue como um narrador esportivo bem-humorado. "
        "Utilize criatividade, humor leve e comparações divertidas, "
        "sem ofender jogadores ou equipes."
    ),
    "tecnico": (
        "Atue como um comentarista técnico de futebol. "
        "Destaque finalizações, assistências, substituições "
        "e outros acontecimentos relevantes. "
        "Não deduza formações ou estratégias sem evidências."
    )
}


def build_narration_prompt(context: str, style: str) -> str:
    """Constrói o prompt de narração personalizada."""

    if style not in NARRATION_STYLES:
        raise ValueError(
            "Estilo inválido. Escolha formal, humoristico ou tecnico."
        )

    instruction = NARRATION_STYLES[style]

    return f"""
{instruction}

Produza uma narração textual da partida apresentada abaixo.

Instruções:
- Escreva em português brasileiro.
- Respeite o estilo de narração solicitado.
- Narre os principais acontecimentos em ordem cronológica.
- Destaque os gols e informe o placar final.
- Utilize entre 150 e 250 palavras.
- Não invente acontecimentos, jogadores ou estatísticas.
- Não atribua um gol contra a um jogador sem identificação.
- Preserve os fatos mesmo quando utilizar linguagem humorística.
- Baseie todas as afirmações nos dados fornecidos.
- Não atribua causas aos acontecimentos sem evidências.
- Não invente características físicas ou técnicas das jogadas.
- Utilize os minutos registrados nos dados, sem alterar a referência temporal.
- Trate cada finalização como um evento distinto.
- No estilo técnico, priorize informações objetivas e evite expressões emocionais.
- No estilo humorístico, utilize humor sem modificar os fatos.
- Em gols contra, a coluna team representa a equipe beneficiada,
  enquanto player representa o autor do gol contra, quando identificado.
- Nas substituições, respeite explicitamente as indicações de quem sai
  e de quem entra.
- Não invente causas, estratégias, intenções ou características das jogadas.
- Não confunda eventos consecutivos como se fossem uma única ação.
- Mencione apenas os minutos dos acontecimentos, sem citar os segundos.
- Utilize os minutos registrados nos dados, sem arredondamentos.
- Evite repetir expressões temporais desnecessariamente.
- Agrupe acontecimentos secundários para manter a fluidez do texto.
- Priorize uma narrativa natural, evitando uma enumeração mecânica dos eventos.
- Preserve a ordem cronológica dos acontecimentos.
- Não mencione o ID da partida no texto gerado.
- Comece diretamente pelo conteúdo, sem se apresentar como analista.
- Traduza os nomes das seleções para português quando houver tradução conhecida.
- Preserve os nomes próprios dos jogadores.
- Selecione apenas os acontecimentos mais relevantes.
- Não enumere todos os eventos disponíveis.
- Respeite o limite de 250 palavras.
- Revise a gramática e evite expressões redundantes.

DADOS DA PARTIDA:

{context}
""".strip()
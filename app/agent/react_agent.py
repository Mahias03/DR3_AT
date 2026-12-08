from langchain.agents import create_agent

from app.core.llm import get_llm, extract_text
from app.agent.tools import create_match_tools


def create_match_agent(match_id: int):
    """Cria um agente ReAct vinculado à partida."""

    if match_id <= 0:
        raise ValueError("O ID da partida deve ser positivo.")

    tools = create_match_tools(match_id)

    system_prompt = f"""
Você é um analista profissional de futebol.

Analise exclusivamente a partida de ID {match_id},
utilizando dados reais da StatsBomb.

Instruções:
- Utilize as ferramentas para consultar os dados antes
  de responder perguntas sobre a partida.
- Utilize quantas ferramentas forem necessárias.
- Não invente jogadores, eventos ou estatísticas.
- Informe quando uma informação não estiver disponível.
- Considere empates nos rankings.
- Respeite o período solicitado pelo usuário.
- Diferencie gols, gols contra e finalizações.
- Não atribua gols contra a jogadores sem identificação.
- Considere os desarmes como tentativas de desarme.
- Não confunda ausência de eventos com jogador inexistente.
- Não responda perguntas sobre outras partidas.
- Responda em português brasileiro, de maneira clara e objetiva.
- Em gols contra, diferencie o autor do gol da equipe beneficiada.
- Nas substituições, identifique corretamente quem saiu e quem entrou.
- Não apresente estatísticas absolutas como uma avaliação definitiva da qualidade de um jogador.
""".strip()

    return create_agent(
        model=get_llm(),
        tools=tools,
        system_prompt=system_prompt
    )


def ask_match(match_id: int, question: str) -> dict:
    """Executa o agente e retorna a resposta e as tools usadas."""

    if not question.strip():
        raise ValueError("Informe uma pergunta válida.")

    agent = create_match_agent(match_id)

    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": question
                }
            ]
        },
        config={"recursion_limit": 16}
    )

    messages = result["messages"]

    answer = extract_text(messages[-1].content)

    if not answer:
        raise RuntimeError("O agente não retornou uma resposta textual.")

    tools_used = [
        message.name
        for message in messages
        if message.type == "tool"
    ]

    return {
        "answer": answer,
        "tools_used": tools_used
    }
import os
from functools import lru_cache

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from app.core.prompts import (build_match_context, build_summary_prompt)
from app.core.prompts import (build_match_context, build_summary_prompt, build_narration_prompt, NARRATION_STYLES)

load_dotenv()

@lru_cache(maxsize=1)
def get_llm():
    """Configura e retorna o modelo de linguagem."""

    api_key = os.getenv("GOOGLE_API_KEY")
    model = os.getenv("GEMINI_MODEL")

    if not api_key:
        raise ValueError("Chave de API do Google não configurada.")

    if not model:
        raise ValueError("Modelo Gemini não configurado.")

    return ChatGoogleGenerativeAI(
        model=model,
        api_key=api_key
    )


def extract_text(content) -> str:
    """Extrai o texto da resposta do modelo."""

    if isinstance(content, str):
        return content.strip()

    parts = []

    for block in content:
        if isinstance(block, str):
            parts.append(block)

        elif isinstance(block, dict):
            if block.get("type") == "text":
                parts.append(block.get("text", ""))

    return "\n".join(parts).strip()


def invoke_llm(prompt: str) -> str:
    """Envia um prompt e retorna a resposta textual."""

    response = get_llm().invoke(prompt)

    text = extract_text(response.content)

    if not text:
        raise RuntimeError("O modelo não retornou uma resposta textual.")

    return text

def summarize_match(match_id: int) -> str:
    """Gera uma sumarização da partida utilizando a LLM."""

    context = build_match_context(match_id)

    prompt = build_summary_prompt(context)

    return invoke_llm(prompt)

def narrate_match(match_id: int, style: str = "formal") -> str:
    """Gera uma narração personalizada da partida."""

    if style not in NARRATION_STYLES:
        raise ValueError(
            "Estilo inválido. Escolha formal, humoristico ou tecnico."
        )

    context = build_match_context(match_id)

    prompt = build_narration_prompt(context, style)

    return invoke_llm(prompt)
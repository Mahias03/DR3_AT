# Football Match Analytics

Projeto acadêmico desenvolvido para a avaliação final
(AT) da disciplina Desenvolvimento de Data-Driven Apps
com Python.

## Objetivo

Desenvolver uma aplicação de análise de partidas de
futebol utilizando dados reais da StatsBomb e recursos
de inteligência artificial generativa.

O projeto contempla duas abordagens:

- FastAPI + LLM.
- Streamlit + LangChain + Agente ReAct.

## Tecnologias

- Python
- StatsBombPy
- Pandas
- Google Gemini
- LangChain
- FastAPI
- Pydantic
- Streamlit
- Plotly
- Pytest

## Configuração do ambiente

Clone o repositório:

```bash
git clone https://github.com/Mahias03/DR3_AT.git
cd DR3_AT
```

Crie e ative o ambiente virtual no Windows:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Instale as dependências:

```bash
python -m pip install -r requirements.txt
```

Crie um arquivo `.env` com base no `.env.example`
e configure sua chave de API do Google Gemini.

## Execução da FastAPI

```bash
python -m uvicorn app.api.main:app --reload
```

Documentação interativa:

http://127.0.0.1:8000/docs

## Endpoints

| Método | Endpoint | Funcionalidade |
|---|---|---|
| GET | / | Informações da API |
| GET | /match_summary | Resumo da partida |
| GET | /player_profile | Perfil do jogador |
| GET | /match_narration | Narração personalizada |

## Exemplos de utilização

Partida de referência: França x Croácia,
final da Copa do Mundo de 2018.

- ID da partida: 8658
- ID de Mbappé: 3009

### Sumarização

`/match_summary?match_id=8658`

### Perfil individual

`/player_profile?match_id=8658&player_id=3009`

### Narração personalizada

`/match_narration?match_id=8658&style=tecnico`

Estilos disponíveis:

- formal
- humoristico
- tecnico

## Convenções estatísticas

- Os minutos jogados consideram o tempo regulamentar
  e a prorrogação, sem contabilizar os acréscimos.
- Os desarmes representam tentativas registradas
  como Duel/Tackle na StatsBomb.
- As disputas de pênaltis são desconsideradas
  nas estatísticas e no placar apresentado.
- As estatísticas são calculadas por Python,
  sem depender da LLM.

## Testes automatizados

```bash
python -m pytest -v
```

## Fonte dos dados

StatsBomb Open Data:

https://github.com/statsbomb/open-data

## Situação do desenvolvimento

- Núcleo de dados implementado.
- Integração com Gemini implementada.
- Sumarização e narração implementadas.
- FastAPI implementada.
- Streamlit e agente ReAct em desenvolvimento.
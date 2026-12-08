
# ⚽ Football Match Analytics

![Python](https://img.shields.io/badge/Python-3.14-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-API-009688)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B)
![LangChain](https://img.shields.io/badge/LangChain-ReAct-8B5CF6)
![Gemini](https://img.shields.io/badge/Google-Gemini-4285F4)
![Tests](https://img.shields.io/badge/Tests-36%20passed-brightgreen)

Projeto acadêmico desenvolvido para a Avaliação Final (AT) da disciplina Desenvolvimento de Data-Driven Apps com Python.

## 1. Objetivo

O Football Match Analytics é uma aplicação de análise de partidas de futebol que combina dados esportivos reais, análise estatística, visualizações interativas e inteligência artificial generativa.

O projeto permite explorar acontecimentos de uma partida, analisar o desempenho dos jogadores, comparar estatísticas e gerar resumos e narrações personalizadas.

Foram desenvolvidas duas abordagens independentes:

- **FastAPI + LLM:** disponibilização das funcionalidades por meio de uma API REST.
- **Streamlit + LangChain + ReAct:** aplicação interativa com dashboard esportivo e assistente inteligente.

Ambas compartilham o mesmo núcleo de processamento de dados e análise estatística.

## 2. Funcionalidades

### FastAPI

- Consulta de partidas pelo ID da StatsBomb.
- Sumarização dos principais acontecimentos.
- Consulta do perfil estatístico dos jogadores.
- Narração personalizada nos estilos formal, humorístico e técnico.
- Validação de entradas e saídas com Pydantic.
- Documentação interativa com Swagger UI.
- Tratamento de erros.

### Streamlit

- Seleção de partidas por ID, competição e temporada.
- Placar e indicadores gerais.
- Mapa interativo de finalizações.
- Comparação estatística entre equipes.
- Linha do tempo dos acontecimentos.
- Ranking de jogadores.
- Filtros por equipe, período e tipo de evento.
- Perfil individual dos jogadores.
- Comparação de jogadores por barras e gráfico radar.
- Gráfico de precisão dos passes.
- Sumarização e narração personalizada.
- Assistente inteligente baseado em um agente ReAct.

## 3. Tecnologias utilizadas

| Tecnologia | Finalidade |
|---|---|
| Python | Desenvolvimento da aplicação |
| StatsBombPy | Obtenção dos dados esportivos |
| Pandas | Tratamento e análise dos dados |
| Google Gemini | Inteligência artificial generativa |
| LangChain | Integração com a LLM e ferramentas |
| LangGraph | Infraestrutura de execução do agente ReAct |
| FastAPI | Desenvolvimento da API REST |
| Pydantic | Validação de dados |
| Streamlit | Interface interativa |
| Plotly | Visualizações gráficas |
| HTML e CSS | Personalização visual |
| Pytest | Testes automatizados |
| Git e GitHub | Controle de versão |

## 4. Arquitetura

```mermaid
flowchart TD
    A[StatsBomb Open Data] --> B[Coleta e processamento]
    B --> C[Nucleo de analise estatistica]
    C --> D[FastAPI]
    C --> E[Streamlit]
    C --> F[Ferramentas do agente]
    F --> G[Agente ReAct]
    G --> E
    C --> H[Construcao de prompts]
    H --> I[Google Gemini]
    I --> D
    I --> E
    I <--> G
```

A arquitetura separa a obtenção dos dados, os cálculos estatísticos, a inteligência artificial e as interfaces de utilização.

As estatísticas são calculadas deterministicamente em Python. A LLM é utilizada para interpretar e comunicar as informações, não para substituir os cálculos.

As aplicações FastAPI e Streamlit podem ser executadas independentemente.

## 5. Estrutura do projeto

```text
DR3_AT/
├── .streamlit/
│   └── config.toml
├── app/
│   ├── core/
│   │   ├── data.py
│   │   ├── analytics.py
│   │   ├── prompts.py
│   │   └── llm.py
│   ├── api/
│   │   ├── main.py
│   │   └── schemas.py
│   ├── agent/
│   │   ├── tools.py
│   │   └── react_agent.py
│   └── ui/
│       ├── streamlit_app.py
│       ├── components.py
│       ├── charts.py
│       └── styles.css
├── tests/
│   ├── test_analytics.py
│   ├── test_api.py
│   └── test_agent.py
├── .env.example
├── .gitignore
├── pytest.ini
├── requirements.txt
└── README.md
```

### Responsabilidades dos módulos

| Módulo | Responsabilidade |
|---|---|
| core | Coleta, processamento, estatísticas e integração com a LLM |
| api | Endpoints REST e validação dos dados |
| agent | Ferramentas e execução do agente ReAct |
| ui | Interface, componentes visuais e gráficos |
| tests | Validação automatizada das funcionalidades |

## 6. Configuração do ambiente

### Pré-requisitos

- Python — ambiente desenvolvido e testado na versão 3.14.6.
- Git.
- Chave de API do Google Gemini.
- Conexão com a internet.

### 6.1. Clonar o repositório

```bash
git clone https://github.com/Mahias03/DR3_AT.git
cd DR3_AT
```

### 6.2. Criar o ambiente virtual

No Windows, utilizando PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 6.3. Instalar as dependências

```powershell
python -m pip install -r requirements.txt
```

### 6.4. Configurar as variáveis de ambiente

Crie o arquivo `.env` a partir do modelo disponibilizado:

```powershell
Copy-Item .env.example .env
```

Configure as seguintes variáveis:

```env
GOOGLE_API_KEY=sua_chave_aqui
GEMINI_MODEL=gemini-3.5-flash-lite
```

A chave pode ser obtida no Google AI Studio:

https://aistudio.google.com/apikey

O arquivo `.env` não deve ser publicado no GitHub.

## 7. Execução da FastAPI

Na raiz do projeto, com o ambiente virtual ativado:

```powershell
python -m uvicorn app.api.main:app --reload
```

Endereços disponíveis:

- API: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

### Endpoints

| Método | Endpoint | Funcionalidade |
|---|---|---|
| GET | `/` | Informações e status da API |
| GET | `/match_summary` | Sumarização da partida |
| GET | `/player_profile` | Perfil estatístico de um jogador |
| GET | `/match_narration` | Narração personalizada |

### Exemplos de utilização

A partida utilizada como referência é a final da Copa do Mundo de 2018, entre França e Croácia.

- ID da partida: `8658`
- ID de Kylian Mbappé: `3009`
- ID de Paul Pogba: `20004`

#### Sumarização

```http
GET /match_summary?match_id=8658
```

Exemplo simplificado de resposta:

```json
{
    "match_id": 8658,
    "summary": "A França venceu a Croácia por 4 a 2..."
}
```

#### Perfil individual

```http
GET /player_profile?match_id=8658&player_id=3009
```

Resposta:

```json
{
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
```

#### Narração personalizada

```http
GET /match_narration?match_id=8658&style=tecnico
```

Exemplo simplificado de resposta:

```json
{
    "match_id": 8658,
    "style": "tecnico",
    "narration": "A França abriu o placar aos 17 minutos..."
}
```

Estilos disponíveis:

- `formal`
- `humoristico`
- `tecnico`

Os conteúdos gerados pela LLM podem variar entre execuções.

## 8. Execução do Streamlit

Na raiz do projeto:

```powershell
python -m streamlit run app/ui/streamlit_app.py
```

A aplicação estará disponível em:

http://localhost:8501

Selecione uma partida por ID ou por competição e temporada e clique em **Carregar partida**.

### Organização da interface

| Aba | Funcionalidade |
|---|---|
| Visão geral | Dashboard, indicadores, gráficos, filtros e resumo |
| Jogadores | Perfil individual e estatísticas |
| Comparação | Comparação gráfica entre dois jogadores |
| Narração | Geração de narrativas personalizadas |
| Assistente IA | Consulta dos dados em linguagem natural |

### Partidas para demonstração

| ID | Partida | Placar |
|---|---|---|
| 8658 | França x Croácia | 4 x 2 |
| 8650 | Brasil x Bélgica | 1 x 2 |
| 8657 | Bélgica x Inglaterra | 2 x 0 |

## 9. Inteligência artificial generativa

O projeto utiliza duas estratégias de integração com modelos de linguagem.

### Stuff — Sumarização e narração

Os acontecimentos relevantes da partida são selecionados, organizados e inseridos no contexto do prompt.

A LLM recebe os dados estruturados e as instruções necessárias para gerar uma resposta textual fundamentada nos acontecimentos registrados.

### ReAct — Assistente inteligente

O agente interpreta a pergunta do usuário, seleciona as ferramentas necessárias, consulta os dados e utiliza os resultados para elaborar a resposta.

```mermaid
flowchart TD
    A[Pergunta do usuario] --> B[Agente ReAct]
    B --> C[Selecao de ferramenta]
    C --> D[Consulta aos dados]
    D --> E[Resultado da ferramenta]
    E --> B
    B --> F[Resposta final]
```

### Ferramentas disponíveis

| Ferramenta | Responsabilidade |
|---|---|
| `consultar_eventos` | Consultar acontecimentos por tipo e período |
| `ranking_jogadores` | Identificar jogadores com maiores números |
| `consultar_jogador` | Consultar estatísticas individuais |
| `comparar_jogadores` | Comparar dois jogadores |

### Exemplos de perguntas

Considerando a partida de ID 8658:

**Pergunta:** Quem realizou mais passes na partida?

**Resultado esperado:** Marcelo Brozović, com 99 passes.

**Pergunta:** Quem realizou mais finalizações no primeiro tempo?

**Resultado esperado:** Ivan Perišić e Domagoj Vida, ambos com duas finalizações.

**Pergunta:** Quem marcou o gol contra e qual equipe foi beneficiada?

**Resultado esperado:** Mario Mandžukić marcou o gol contra a favor da França.

**Pergunta:** Compare o desempenho de Mbappé e Pogba.

O agente consulta as estatísticas individuais e apresenta uma comparação fundamentada nos dados.

## 10. Convenções estatísticas

- Os minutos jogados consideram o tempo regulamentar e a prorrogação, sem contabilizar os acréscimos.
- Os desarmes representam tentativas registradas como Duel/Tackle na StatsBomb.
- A precisão dos passes é calculada pela proporção de passes completos.
- As finalizações incluem os chutes que resultaram em gols.
- Gols contra são contabilizados uma única vez no placar da equipe beneficiada.
- O autor do gol contra é identificado quando existe uma correspondência confiável nos dados.
- As disputas de pênaltis são desconsideradas nas estatísticas e no placar apresentado.
- O mapa de finalizações utiliza as coordenadas da StatsBomb, espelhando uma das equipes para facilitar a visualização.
- O gráfico radar utiliza valores normalizados pelo maior resultado da partida, exceto a precisão dos passes, que possui escala percentual própria.
- A comparação entre jogadores considera números absolutos, sem ajuste pelo tempo jogado.

## 11. Testes automatizados

Os testes foram desenvolvidos utilizando Pytest.

Para executá-los:

```powershell
python -m pytest -v
```

### Distribuição dos testes

| Categoria | Quantidade |
|---|---:|
| Coleta e análise estatística | 12 |
| Endpoints da FastAPI | 12 |
| Agente ReAct e ferramentas | 12 |
| Total | 36 |

Resultado obtido durante a validação:

```text
36 passed
```

Os testes verificam:

- Obtenção e processamento dos dados.
- Cálculo do placar.
- Estatísticas e minutos jogados.
- Perfis e comparações de jogadores.
- Identificação de gols contra e substituições.
- Validação dos endpoints.
- Tratamento de parâmetros inválidos.
- Tratamento de falhas de serviços externos.
- Funcionamento das ferramentas do agente.
- Identificação de empates nos rankings.
- Extração das respostas e identificação das ferramentas utilizadas.

Os testes da API e de execução do agente utilizam respostas simuladas quando necessário, evitando o consumo da API do Gemini.

Os testes de integração com a StatsBomb utilizam dados públicos reais e dependem de conexão com a internet.

## 12. Limitações

- A disponibilidade das partidas depende da cobertura da StatsBomb Open Data.
- As funcionalidades generativas dependem da disponibilidade e dos limites da API do Gemini.
- As respostas da LLM podem apresentar pequenas imprecisões interpretativas ou variações de linguagem.
- Eventos muito próximos podem se sobrepor nas visualizações temporais.
- Os minutos jogados são estimativas baseadas nos acontecimentos registrados.
- O assistente mantém o histórico visual das perguntas e respostas, mas cada consulta é processada independentemente.

## 13. Fonte dos dados

Os dados esportivos utilizados neste projeto são disponibilizados pela StatsBomb Open Data.

https://github.com/statsbomb/open-data

O projeto utiliza esses dados para fins acadêmicos e educacionais.
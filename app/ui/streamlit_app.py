import streamlit as st

from app.core.analytics import (get_key_events, get_player_stats, get_player_profile, compare_players)
from app.core.llm import summarize_match, narrate_match
from app.agent.react_agent import ask_match

from app.ui.components import (load_styles, render_header, render_scoreboard, render_kpis, render_player_card, render_player_comparison, render_event_explorer)
from app.ui.charts import (shot_map, team_comparison, match_timeline, player_ranking, passing_chart, player_radar)

from app.core.data import (get_competitions, get_matches)

st.set_page_config(page_title="Football Match Analytics", page_icon="⚽", layout="wide")

load_styles()
render_header()


# Barra lateral

st.sidebar.header("Configurações")

selection_mode = st.sidebar.radio("Forma de seleção", ["Por ID", "Por competição"])

match_id = None

if selection_mode == "Por ID":

    match_id = st.sidebar.number_input(
        "ID da partida",
        min_value=1,
        value=8658,
        step=1
    )

else:

    try:
        competitions = get_competitions().sort_values(["competition_name", "season_name"])

        competition_options = {
            (int(row.competition_id), int(row.season_id)):
            f"{row.competition_name} — {row.season_name} ({row.competition_gender})"
            for row in competitions.itertuples()
        }

        selected = st.sidebar.selectbox(
            "Competição e temporada",
            options=list(competition_options),
            format_func=lambda value: competition_options[value]
        )

        if selected is not None:

            matches = get_matches(*selected).sort_values("match_date", ascending=False)

            match_options = {
                int(row.match_id):
                f"{row.home_team} {row.home_score} × {row.away_score} {row.away_team} | {row.match_date}"
                for row in matches.itertuples()
            }

            match_id = st.sidebar.selectbox(
                "Partida",
                options=list(match_options),
                format_func=lambda value: match_options[value]
            )

            if match_id is not None:
                st.sidebar.caption(f"ID da partida: {match_id}")

    except Exception:
        st.sidebar.error("Não foi possível consultar as partidas disponíveis.")

if st.sidebar.button("Carregar partida", type="primary", disabled=match_id is None):

    try:
        with st.spinner("Carregando dados da partida..."):
            events = get_key_events(int(match_id))
            stats = get_player_stats(int(match_id))

        st.session_state["match_data"] = {
            "match_id": int(match_id),
            "events": events,
            "stats": stats
        }

        st.session_state["summary"] = ""
        st.session_state["narration"] = ""
        st.session_state["chat_history"] = []

        st.sidebar.success("Partida carregada!")

    except Exception:
        st.sidebar.error(
            "Não foi possível carregar a partida. "
            "Verifique o ID e sua conexão."
        )

st.sidebar.divider()
st.sidebar.caption("Fonte: StatsBomb Open Data")


# Dados da partida carregada

if "match_data" not in st.session_state:
    st.info("Informe o ID e clique em Carregar partida.")
    st.stop()

data = st.session_state["match_data"]

match_id = data["match_id"]
events = data["events"]
stats = data["stats"]

teams = stats["team"].unique().tolist()

goals = events[
    events["event"].isin(["Gol", "Gol contra"])
]

score = goals.groupby("team").size().to_dict()

render_scoreboard(match_id, teams, score)

# Organização das abas

tab_overview, tab_players, tab_comparison, tab_narration, tab_agent = st.tabs([
    "Visão geral",
    "Jogadores",
    "Comparação",
    "Narração",
    "Assistente IA"
])


# Aba 1 — Visão geral

with tab_overview:

    render_kpis(
        goals=len(goals),
        shots=stats["shots"].sum(),
        assists=stats["assists"].sum(),
        cards=events["event"].eq("Cartão").sum()
    )

    # Dashboard de análise da partida

    col_left, col_right = st.columns([1, 1])

    with col_left:

        with st.container(border=True):

            st.subheader("Mapa de finalizações")

            st.plotly_chart(
                shot_map(match_id, teams),
                width="stretch",
                theme=None,
                key="match_shot_map"
            )

            st.caption("○ Finalização sem gol | ◇ Gol")

    with col_right:

        with st.container(border=True):

            st.subheader("Estatísticas das equipes")

            st.plotly_chart(
                team_comparison(stats, events, teams),
                width="stretch",
                theme=None,
                key="match_team_comparison"
            )

    # Linha do tempo

    with st.container(border=True):

        st.subheader("Linha do tempo")

        st.plotly_chart(
            match_timeline(events, teams),
            width="stretch",
            theme=None,
            key="match_timeline"
        )

    # Ranking de jogadores

    with st.container(border=True):

        st.subheader("Destaques da partida")

        ranking_metrics = {
            "Passes": "passes",
            "Finalizações": "shots",
            "Gols": "goals",
            "Assistências": "assists",
            "Tentativas de desarme": "tackles",
            "Interceptações": "interceptions"
        }

        selected_metric = st.selectbox(
            "Estatística do ranking",
            options=list(ranking_metrics),
            key="ranking_metric"
        )

        st.plotly_chart(
            player_ranking(
                stats,
                ranking_metrics[selected_metric],
                selected_metric,
                teams
            ),
            width="stretch",
            theme=None,
            key="match_player_ranking"
        )

    with st.container(border=True):
        render_event_explorer(events, teams)

    st.subheader("Resumo da partida")

    if st.button("Gerar resumo"):

        try:
            with st.spinner("Gerando resumo..."):
                st.session_state["summary"] = summarize_match(
                    match_id
                )

        except Exception:
            st.error("Não foi possível gerar o resumo.")

    if st.session_state.get("summary"):

        with st.container(border=True):
            st.markdown("#### Análise da partida")
            st.caption("Gerado por IA com base nos eventos registrados pela StatsBomb.")
            st.markdown(st.session_state["summary"])


# Jogadores que participaram da partida

active_players = stats[
    stats["minutes_played"] > 0
]

player_options = {
    int(row.player_id): f"{row.player} — {row.team}"
    for row in active_players.itertuples()
}

player_ids = list(player_options)


# Aba 2 — Jogadores

with tab_players:

    st.subheader("Perfil individual")

    player_id = st.selectbox(
        "Selecione um jogador",
        options=player_ids,
        format_func=lambda value: player_options[value],
        key="profile_player"
    )

    if player_id is not None:

        profile = get_player_profile(match_id, player_id)

        render_player_card(profile)

        render_kpis(goals=profile["goals"], shots=profile["shots"], assists=profile["assists"], cards=profile["yellow_cards"] + profile["red_cards"])

        col_left, col_right = st.columns(2)

        with col_left:
            with st.container(border=True):

                st.subheader("Distribuição de passes")

                st.plotly_chart(
                    passing_chart(profile),
                    width="stretch",
                    theme=None,
                    key="player_passing_chart"
                )

                c1, c2 = st.columns(2)

                c1.metric("Passes realizados", profile["passes"])
                c2.metric("Passes certos", profile["completed_passes"])

        with col_right:
            with st.container(border=True):

                st.subheader("Desempenho defensivo")

                c1, c2 = st.columns(2)

                c1.metric("Tentativas de desarme", profile["tackles"], border=True)
                c2.metric("Interceptações", profile["interceptions"], border=True)

                c3, c4 = st.columns(2)

                c3.metric("Cartões amarelos", profile["yellow_cards"], border=True)
                c4.metric("Cartões vermelhos", profile["red_cards"], border=True)


# Aba 3 — Comparação

with tab_comparison:

    st.subheader("Comparação de desempenho")

    col1, col2 = st.columns(2)

    player_1 = col1.selectbox(
        "Primeiro jogador",
        options=player_ids,
        format_func=lambda value: player_options[value],
        key="comparison_1"
    )

    player_2 = col2.selectbox(
        "Segundo jogador",
        options=player_ids,
        index=1 if len(player_ids) > 1 else 0,
        format_func=lambda value: player_options[value],
        key="comparison_2"
    )

    if player_1 is not None and player_2 is not None:

        if player_1 == player_2:
            st.warning("Selecione dois jogadores diferentes.")

        else:

            comparison = compare_players(match_id, player_1, player_2)

            player_a, player_b = comparison.to_dict(orient="records")

            col1, col2 = st.columns(2)

            with col1:
                render_player_card(player_a, "purple")

            with col2:
                render_player_card(player_b, "teal")

            col_radar, col_stats = st.columns([1, 1])

            with col_radar:
                with st.container(border=True):

                    st.subheader("Radar de desempenho")

                    st.plotly_chart(
                        player_radar(comparison, stats),
                        width="stretch",
                        theme=None,
                        key="comparison_radar"
                    )

                    st.caption(
                        "Valores normalizados pelo maior resultado da partida. "
                        "A precisão dos passes utiliza uma escala percentual."
                    )

            with col_stats:
                with st.container(border=True):

                    st.subheader("Comparação estatística")

                    render_player_comparison(player_a, player_b)

    st.caption("A comparação utiliza números absolutos da partida, sem ajuste pelo tempo jogado.")


# Aba 4 — Narração

with tab_narration:

    st.subheader("Narração personalizada")

    styles = {
        "Formal": "formal",
        "Humorístico": "humoristico",
        "Técnico": "tecnico"
    }

    selected_style = st.segmented_control(
        "Estilo de narração",
        options=list(styles),
        default="Formal",
        selection_mode="single"
    )

    if st.button("Gerar narração", disabled=selected_style is None):

        try:
            with st.spinner("Gerando narração..."):

                st.session_state["narration"] = narrate_match(
                    match_id,
                    styles[selected_style]
                )

                st.session_state["narration_style"] = selected_style

        except Exception:
            st.error("Não foi possível gerar a narração.")

    if st.session_state.get("narration"):

        with st.container(border=True):
            st.markdown("#### Narração da partida")
            st.caption(f"Estilo: {st.session_state['narration_style']}")
            st.markdown(st.session_state["narration"])


# Aba 5 — Assistente IA

with tab_agent:

    col_title, col_clear = st.columns([4, 1])

    col_title.subheader("Football Intelligence")

    st.session_state.setdefault("chat_history", [])

    if col_clear.button("Limpar conversa"):
        st.session_state["chat_history"] = []

    st.caption(
        "Assistente inteligente de análise esportiva "
        "baseado em um agente ReAct."
    )

    # Área fixa e rolável para as mensagens

    chat_container = st.container(
        height=450,
        border=True
    )

    with chat_container:

        if not st.session_state["chat_history"]:
            st.markdown("### Como posso ajudar?")
            st.caption(
                "Pergunte sobre jogadores, gols, passes, "
                "finalizações ou comparações de desempenho."
            )

        for message in st.session_state["chat_history"]:

            with st.chat_message(message["role"]):

                st.markdown(message["content"])

                if message.get("tools_used"):
                    st.caption(
                        "Ferramentas utilizadas: "
                        + ", ".join(message["tools_used"])
                    )

    # Campo de entrada fora da área de mensagens

    question = st.chat_input(
        "Faça uma pergunta sobre a partida...",
        key="agent_question"
    )

    if question:

        st.session_state["chat_history"].append({
            "role": "user",
            "content": question
        })

        with chat_container:

            with st.chat_message("user"):
                st.markdown(question)

            with st.chat_message("assistant"):

                try:
                    with st.spinner("Analisando a partida..."):
                        result = ask_match(match_id, question)

                    answer = result["answer"]
                    tools_used = result["tools_used"]

                    st.markdown(answer)

                    if tools_used:
                        st.caption(
                            "Ferramentas utilizadas: "
                            + ", ".join(tools_used)
                        )

                    st.session_state["chat_history"].append({
                        "role": "assistant",
                        "content": answer,
                        "tools_used": tools_used
                    })

                except Exception:

                    error_message = (
                        "Não foi possível processar a pergunta. "
                        "Tente novamente."
                    )

                    st.error(error_message)

                    st.session_state["chat_history"].append({
                        "role": "assistant",
                        "content": error_message
                    })

        st.rerun()
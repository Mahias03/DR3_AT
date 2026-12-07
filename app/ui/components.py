from pathlib import Path
from html import escape

import streamlit as st


def load_styles():
    """Carrega a identidade visual da aplicação."""

    css_path = Path(__file__).with_name("styles.css")
    st.html(css_path)


def render_header():
    """Exibe o cabeçalho da aplicação."""

    st.html("""
    <div class="fa-header">
        <div class="fa-eyebrow">
            Football intelligence
        </div>

        <h1>Football Analytics</h1>

        <div class="fa-subtitle">
            Dados reais · Desempenho · Inteligência artificial
        </div>
    </div>
    """)


def render_scoreboard(match_id, teams, score):
    """Exibe o placar personalizado da partida."""

    if len(teams) != 2:
        st.warning("Não foi possível identificar as duas equipes.")
        return

    team_a, team_b = teams

    goals_a = int(score.get(team_a, 0))
    goals_b = int(score.get(team_b, 0))

    name_a = escape(team_a)
    name_b = escape(team_b)

    initials_a = escape(team_a[:3].upper())
    initials_b = escape(team_b[:3].upper())

    st.html(f"""
    <div class="fa-scoreboard">

        <div class="fa-score-top">
            <span class="fa-eyebrow">Match Center</span>
            <span class="fa-subtitle">#{int(match_id)}</span>
        </div>

        <div class="fa-score-grid">

            <div>
                <div class="fa-team-badge fa-team-purple">
                    {initials_a}
                </div>
                <div class="fa-team-name">{name_a}</div>
            </div>

            <div>
                <div class="fa-score">
                    {goals_a} : {goals_b}
                </div>
                <div class="fa-score-label">
                    Placar final*
                </div>
            </div>

            <div>
                <div class="fa-team-badge fa-team-teal">
                    {initials_b}
                </div>
                <div class="fa-team-name">{name_b}</div>
            </div>

        </div>

        <div class="fa-score-footer">
            *Sem disputas de pênaltis · StatsBomb Open Data
        </div>

    </div>
    """)


def render_kpis(goals, shots, assists, cards):
    """Exibe os indicadores da partida."""

    metrics = [
        ("⚽", "Gols", goals),
        ("🎯", "Finalizações", shots),
        ("👟", "Assistências", assists),
        ("🟨", "Cartões", cards)
    ]

    cards_html = ""

    for icon, label, value in metrics:

        cards_html += f"""
        <div class="fa-kpi">
            <div class="fa-kpi-icon">{icon}</div>
            <div class="fa-kpi-value">{int(value)}</div>
            <div class="fa-kpi-label">{label}</div>
        </div>
        """

    st.html(f"""
    <div class="fa-kpi-grid">
        {cards_html}
    </div>
    """)

def render_player_card(profile, color="purple"):
    """Exibe o cartão de identificação do jogador."""

    name = str(profile["player"])
    initials = "".join(part[0] for part in name.split()[:2]).upper()

    css_class = "teal" if color == "teal" else ""

    st.html(f"""
    <div class="fa-player {css_class}">
        <div class="fa-player-avatar">{escape(initials)}</div>
        <div>
            <div class="fa-eyebrow">Player Profile</div>
            <div class="fa-player-name">{escape(name)}</div>
            <div class="fa-subtitle">
                {escape(str(profile["team"]))} · ID {int(profile["player_id"])}
            </div>
            <div class="fa-subtitle">
                {int(profile["minutes_played"])} minutos em campo
            </div>
        </div>
    </div>
    """)

PLAYER_METRICS = {
    "minutes_played": "Minutos jogados",
    "goals": "Gols",
    "assists": "Assistências",
    "shots": "Finalizações",
    "passes": "Passes",
    "completed_passes": "Passes certos",
    "pass_accuracy": "Precisão dos passes",
    "tackles": "Tentativas de desarme",
    "interceptions": "Interceptações",
    "yellow_cards": "Cartões amarelos",
    "red_cards": "Cartões vermelhos"
}


def render_player_comparison(player_a, player_b):
    """Exibe barras comparativas entre dois jogadores."""

    rows = []

    for metric, label in PLAYER_METRICS.items():

        a = float(player_a[metric])
        b = float(player_b[metric])

        maximum = max(a, b, 1)

        width_a = a / maximum * 100
        width_b = b / maximum * 100

        if metric == "pass_accuracy":
            value_a = f"{a:.2f}%"
            value_b = f"{b:.2f}%"
        else:
            value_a = str(int(a))
            value_b = str(int(b))

        rows.append(f"""
        <div class="fa-compare-row">
            <div class="fa-compare-labels">
                <span class="fa-compare-left">{value_a}</span>
                <span>{label}</span>
                <span class="fa-compare-right">{value_b}</span>
            </div>

            <div class="fa-compare-bars">
                <div class="fa-bar-track fa-bar-left">
                    <div class="fa-bar-fill"
                         style="width:{width_a}%;background:#8B5CF6">
                    </div>
                </div>
                <div class="fa-bar-track">
                    <div class="fa-bar-fill"
                         style="width:{width_b}%;background:#2DD4BF">
                    </div>
                </div>
            </div>
        </div>
        """)

    st.html("".join(rows))

EVENT_DETAILS = {
    "Goal": "Gol",
    "Off T": "Para fora",
    "Wayward": "Sem direção",
    "Blocked": "Bloqueada",
    "Saved": "Defendida",
    "Post": "Na trave",
    "Saved to Post": "Defendida na trave",
    "Saved Off Target": "Defendida fora do alvo",
    "Yellow Card": "Cartão amarelo",
    "Red Card": "Cartão vermelho",
    "Second Yellow": "Segundo cartão amarelo"
}

PERIOD_LABELS = {
    1: "Primeiro tempo",
    2: "Segundo tempo",
    3: "Primeira prorrogação",
    4: "Segunda prorrogação"
}


def render_event_explorer(events, teams):
    """Exibe eventos com filtros interativos."""

    st.subheader("Explorador de eventos")

    col1, col2, col3 = st.columns(3)

    selected_teams = col1.multiselect("Equipes", options=teams)

    selected_events = col2.multiselect(
        "Tipos de evento",
        options=events["event"].unique().tolist()
    )

    selected_periods = col3.multiselect(
        "Períodos",
        options=sorted(events["period"].unique().tolist()),
        format_func=lambda value: PERIOD_LABELS.get(value, str(value))
    )

    filtered = events.copy()

    if selected_teams:
        filtered = filtered[filtered["team"].isin(selected_teams)]

    if selected_events:

        if "Gol" in selected_events:
            selected_events = selected_events + ["Gol contra"]

        filtered = filtered[filtered["event"].isin(selected_events)]

    if selected_periods:
        filtered = filtered[filtered["period"].isin(selected_periods)]

    filtered["detail"] = filtered["detail"].replace(EVENT_DETAILS)
    filtered["period"] = filtered["period"].map(PERIOD_LABELS)
    filtered["player"] = filtered["player"].replace("", "Não identificado")

    filtered["tempo"] = (
        filtered["minute"].astype(str)
        + ":"
        + filtered["second"].astype(str).str.zfill(2)
    )

    filtered = filtered[
        ["period", "tempo", "team", "player", "event", "detail"]
    ].rename(columns={
        "period": "Período",
        "tempo": "Tempo",
        "team": "Equipe",
        "player": "Jogador",
        "event": "Evento",
        "detail": "Detalhes"
    })

    st.caption(f"{len(filtered)} de {len(events)} eventos encontrados")

    if filtered.empty:
        st.info("Nenhum evento corresponde aos filtros selecionados.")
    else:
        st.dataframe(filtered, hide_index=True, width="stretch")
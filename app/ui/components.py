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
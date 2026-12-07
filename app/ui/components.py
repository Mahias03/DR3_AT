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
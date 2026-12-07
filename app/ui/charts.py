import math

import plotly.graph_objects as go

from app.core.data import get_events


PURPLE = "#8B5CF6"
TEAL = "#2DD4BF"
PANEL = "#181525"
TEXT = "#F1F0F7"
MUTED = "#A7A0BA"
GRID = "#352A4B"


def style_chart(fig, height=350):
    """Aplica a identidade visual aos gráficos."""

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=PANEL,
        plot_bgcolor=PANEL,
        font=dict(color=TEXT, size=12),
        height=height,
        margin=dict(l=20, r=20, t=25, b=25),
        legend=dict(
            orientation="h",
            y=-0.15
        ),
        hoverlabel=dict(bgcolor=PANEL)
    )

    return fig

def shot_map(match_id, teams):
    """Exibe a localização das finalizações no campo."""

    events = get_events(match_id)

    shots = events[
        (events["type"] == "Shot")
        & (events["period"].isin([1, 2, 3, 4]))
    ]

    fig = go.Figure()

    line = dict(color="#638078", width=1.5)

    # Contorno do campo
    fig.add_shape(
        type="rect",
        x0=0, y0=0, x1=120, y1=80,
        fillcolor="#172925",
        line=line,
        layer="below"
    )

    # Faixas do gramado
    for x in range(0, 120, 20):
        fig.add_shape(
            type="rect",
            x0=x, x1=x + 10,
            y0=0, y1=80,
            fillcolor="rgba(255,255,255,0.025)",
            line=dict(width=0),
            layer="below"
        )

    # Linha e círculo central
    fig.add_shape(
        type="line",
        x0=60, x1=60,
        y0=0, y1=80,
        line=line
    )

    fig.add_shape(
        type="circle",
        x0=50, x1=70,
        y0=30, y1=50,
        line=line
    )

    # Grandes e pequenas áreas
    for x0, x1 in [(0, 18), (102, 120)]:
        fig.add_shape(
            type="rect",
            x0=x0, x1=x1,
            y0=18, y1=62,
            line=line
        )

    for x0, x1 in [(0, 6), (114, 120)]:
        fig.add_shape(
            type="rect",
            x0=x0, x1=x1,
            y0=30, y1=50,
            line=line
        )

    # Gols
    for x0, x1 in [(-2, 0), (120, 122)]:
        fig.add_shape(
            type="rect",
            x0=x0, x1=x1,
            y0=36, y1=44,
            line=line
        )

    colors = [PURPLE, TEAL]

    # Finalizações de cada equipe
    for i, team in enumerate(teams):

        team_shots = shots[shots["team"] == team]

        x_values = []
        y_values = []
        hover_text = []
        sizes = []
        symbols = []

        for row in team_shots.itertuples():

            location = getattr(row, "location", None)

            if not isinstance(location, (list, tuple)):
                continue

            if len(location) < 2:
                continue

            x, y = location[:2]

            if not all(math.isfinite(v) for v in (x, y)):
                continue

            # Cada equipe ataca um lado do campo
            if i == 1:
                x, y = 120 - x, 80 - y

            outcome = getattr(row, "shot_outcome", "")
            is_goal = outcome == "Goal"

            x_values.append(x)
            y_values.append(y)

            sizes.append(17 if is_goal else 10)
            symbols.append("diamond" if is_goal else "circle")

            hover_text.append(
                f"{row.player}<br>"
                f"{team}<br>"
                f"Minuto: {row.minute}<br>"
                f"Resultado: {outcome}"
            )

        fig.add_trace(go.Scatter(
            x=x_values,
            y=y_values,
            mode="markers",
            name=team,
            legendgroup=team,
            showlegend=False,
            text=hover_text,
            hovertemplate="%{text}<extra></extra>",
            marker=dict(
                color=colors[i % 2],
                size=sizes,
                symbol=symbols,
                opacity=0.85,
                line=dict(color="#F1F0F7", width=1)
            )
        ))

        # Legenda independente dos símbolos do campo
        fig.add_trace(go.Scatter(
            x=[None],
            y=[None],
            mode="markers",
            name=team,
            legendgroup=team,
            showlegend=True,
            hoverinfo="skip",
            marker=dict(color=colors[i % 2], size=12, symbol="square")
        ))

    fig.update_xaxes(
        range=[-4, 124],
        visible=False,
        fixedrange=True
    )

    fig.update_yaxes(
        range=[84, -4],
        visible=False,
        scaleanchor="x",
        scaleratio=1,
        fixedrange=True
    )

    return style_chart(fig, height=400)

def team_comparison(stats, events, teams):
    """Compara as estatísticas das duas equipes."""

    team_a, team_b = teams

    goals = events[
        events["event"].isin(["Gol", "Gol contra"])
    ]

    def get_totals(team):

        players = stats[stats["team"] == team]

        return [
            int(goals["team"].eq(team).sum()),
            int(players["shots"].sum()),
            int(players["passes"].sum()),
            int(players["completed_passes"].sum()),
            int(players["assists"].sum()),
            int(players["tackles"].sum()),
            int(players["interceptions"].sum()),
            int(
                (
                    (events["team"] == team)
                    & (events["event"] == "Cartão")
                ).sum()
            )
        ]

    labels = [
        "Gols",
        "Finalizações",
        "Passes",
        "Passes certos",
        "Assistências",
        "Tentativas de desarme",
        "Interceptações",
        "Cartões"
    ]

    values_a = get_totals(team_a)
    values_b = get_totals(team_b)

    normalized_a = []
    normalized_b = []

    for a, b in zip(values_a, values_b):
        total = a + b

        normalized_a.append(-a / total if total else 0)
        normalized_b.append(b / total if total else 0)

    fig = go.Figure()

    fig.add_trace(go.Bar(
        y=labels,
        x=normalized_a,
        orientation="h",
        name=team_a,
        marker_color=PURPLE,
        text=values_a,
        textposition="auto",
        textangle=0,
        hovertemplate="%{y}: %{text}<extra></extra>"
    ))

    fig.add_trace(go.Bar(
        y=labels,
        x=normalized_b,
        orientation="h",
        name=team_b,
        marker_color=TEAL,
        text=values_b,
        textposition="auto",
        textangle=0,
        hovertemplate="%{y}: %{text}<extra></extra>"
    ))

    fig.update_layout(
        barmode="relative",
        bargap=0.45
    )

    fig.update_xaxes(
        range=[-1.1, 1.1],
        showticklabels=False,
        showgrid=False,
        zerolinecolor=GRID
    )

    fig.update_yaxes(
        autorange="reversed",
        showgrid=False
    )

    return style_chart(fig, height=400)

def match_timeline(events, teams):
    """Exibe os principais acontecimentos da partida."""

    fig = go.Figure()

    colors = dict(zip(teams, [PURPLE, TEAL]))

    symbols = {
        "Gol": "diamond",
        "Gol contra": "diamond-open",
        "Cartão": "square",
        "Substituição": "triangle-up",
        "Assistência": "circle"
    }

    for event, symbol in symbols.items():
        selected = events[events["event"] == event]

        if selected.empty:
            continue

        # Eventos reais com as cores das equipes
        fig.add_trace(go.Scatter(
            x=selected["minute"] + selected["second"] / 60,
            y=selected["team"],
            mode="markers",
            name=event,
            legendgroup=event,
            showlegend=False,
            marker=dict(
                size=13,
                symbol=symbol,
                color=[colors.get(team, MUTED) for team in selected["team"]],
                line=dict(color=TEXT, width=1)
            ),
            text=[
                f"{row.player or 'Não identificado'}<br>{row.event}<br>{row.detail}"
                for row in selected.itertuples()
            ],
            hovertemplate="%{text}<br>Tempo: %{x:.2f} min<extra></extra>"
        ))

        # Legenda com símbolos neutros
        fig.add_trace(go.Scatter(
            x=[None],
            y=[None],
            mode="markers",
            name=event,
            legendgroup=event,
            showlegend=True,
            hoverinfo="skip",
            marker=dict(size=12, symbol=symbol, color="#D1D5DB")
        ))

    fig.update_xaxes(
        title="Minutos da partida",
        dtick=15,
        gridcolor=GRID,
        rangemode="tozero"
    )

    fig.update_yaxes(showgrid=False, categoryorder="array", categoryarray=teams[::-1])

    return style_chart(fig, height=240)

def player_ranking(stats, metric, label, teams):
    """Exibe os jogadores com melhores números."""

    ranking = (
        stats[stats["minutes_played"] > 0]
        .sort_values(metric, ascending=False)
        .head(8)
    )

    colors = {
        team: color
        for team, color in zip(teams, [PURPLE, TEAL])
    }

    fig = go.Figure(go.Bar(
        x=ranking[metric],
        y=ranking["player"],
        orientation="h",
        marker_color=[
            colors.get(team, MUTED)
            for team in ranking["team"]
        ],
        text=ranking[metric],
        textposition="auto",
        hovertemplate="%{y}: %{x}<extra></extra>"
    ))

    fig.update_yaxes(
        autorange="reversed",
        showgrid=False
    )

    fig.update_xaxes(
        title=label,
        gridcolor=GRID
    )

    return style_chart(fig, height=330)

def passing_chart(profile):
    """Exibe a proporção de passes certos e incompletos."""

    completed = profile["completed_passes"]
    incomplete = profile["passes"] - completed

    fig = go.Figure()

    if profile["passes"] == 0:
        fig.add_annotation(text="Nenhum passe registrado", showarrow=False)
        return style_chart(fig, height=300)

    fig.add_trace(go.Pie(
        labels=["Passes certos", "Passes incompletos"],
        values=[completed, incomplete],
        hole=0.78,
        marker=dict(colors=[PURPLE, GRID]),
        textinfo="none",
        sort=False,
        hovertemplate="%{label}: %{value}<extra></extra>"
    ))

    fig.add_annotation(
        text=f"<b>{profile['pass_accuracy']:.1f}%</b>",
        x=0.5,
        y=0.5,
        showarrow=False,
        font=dict(size=28, color=TEXT)
    )

    return style_chart(fig, height=300)

def player_radar(comparison, stats):
    """Compara jogadores em uma escala normalizada."""

    metrics = {
        "goals": "Gols",
        "shots": "Finalizações",
        "passes": "Passes",
        "pass_accuracy": "Precisão",
        "tackles": "Desarmes",
        "interceptions": "Interceptações"
    }

    active = stats[stats["minutes_played"] > 0]

    labels = list(metrics.values())

    fig = go.Figure()

    colors = [PURPLE, TEAL]

    fills = [
        "rgba(139,92,246,0.20)",
        "rgba(45,212,191,0.20)"
    ]

    for i, player in enumerate(comparison.to_dict(orient="records")):

        values = []
        raw_values = []

        for metric in metrics:

            value = float(player[metric])

            if metric == "pass_accuracy":
                maximum = 100
            else:
                maximum = max(float(active[metric].max()), 1)

            values.append(value / maximum * 100)

            raw_values.append(
                f"{value:.2f}%" if metric == "pass_accuracy" else str(int(value))
            )

        fig.add_trace(go.Scatterpolar(
            r=values + [values[0]],
            theta=labels + [labels[0]],
            customdata=raw_values + [raw_values[0]],
            name=player["player"],
            fill="toself",
            fillcolor=fills[i],
            line=dict(color=colors[i], width=2),
            marker=dict(size=6),
            hovertemplate="%{theta}: %{customdata}<extra></extra>"
        ))

    style_chart(fig, height=400)

    fig.update_layout(
        polar=dict(
            bgcolor=PANEL,
            radialaxis=dict(
                range=[0, 100],
                showticklabels=False,
                gridcolor=GRID
            ),
            angularaxis=dict(gridcolor=GRID)
        ),
        margin=dict(l=55, r=55, t=40, b=60)
    )

    
    
    return fig
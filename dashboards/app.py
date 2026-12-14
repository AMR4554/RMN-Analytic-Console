
import pandas as pd
from dash import Dash, html, dcc, dash_table, Input, Output
import plotly.express as px
import dash_bootstrap_components as dbc

# =====================================
# COLORS
# =====================================

PURPLE = "#7B2CBF"
GREEN = "#2DC653"
BLUE = "#3A86FF"
DARK_PURPLE = "#4A0D67"
WHITE = "#FFFFFF"
BG = "#F4F2F8"

# =====================================
# LOAD DATA
# =====================================

df = pd.read_csv(
    r"C:\Users\Hp\Desktop\RMN\data\rmn_dashboard_dataset.csv"
)

# Detect ROAS column
roas_col = "roas_x" if "roas_x" in df.columns else "roas"

# =====================================
# DASH APP
# =====================================

app = Dash(
    __name__,
    external_stylesheets=[dbc.themes.BOOTSTRAP]
)

# =====================================
# CARD STYLE HELPER
# =====================================

def kpi_card(title, value, bg_color, icon=""):
    return dbc.Col(
        dbc.Card(
            dbc.CardBody([
                html.Div(
                    icon,
                    style={
                        "fontSize": "28px",
                        "marginBottom": "6px"
                    }
                ),
                html.P(
                    title,
                    style={
                        "color": "rgba(255,255,255,0.85)",
                        "fontSize": "13px",
                        "fontWeight": "600",
                        "letterSpacing": "0.8px",
                        "textTransform": "uppercase",
                        "marginBottom": "4px"
                    }
                ),
                html.H3(
                    value,
                    style={
                        "color": WHITE,
                        "fontWeight": "800",
                        "fontSize": "22px",
                        "marginBottom": "0"
                    }
                )
            ],
            style={
                "padding": "20px 24px"
            }),
            style={
                "backgroundColor": bg_color,
                "borderRadius": "14px",
                "border": "none",
                "boxShadow": "0 4px 16px rgba(0,0,0,0.12)",
                "minHeight": "130px"
            }
        ),
        xs=12, sm=6, md=6, lg=3,
        style={"marginBottom": "16px"}
    )

# =====================================
# LAYOUT
# =====================================

app.layout = dbc.Container([

    html.Br(),

    html.H1(
        "Retail Media Advertiser Health Console",
        style={
            "textAlign": "center",
            "color": DARK_PURPLE,
            "fontWeight": "bold",
            "fontSize": "26px"
        }
    ),

    html.P(
        "Monitor advertiser retention, churn risk and scale opportunities",
        style={
            "textAlign": "center",
            "color": "#666",
            "marginBottom": "16px"
        }
    ),

    html.Hr(),

    # FILTERS
    dbc.Row([

        dbc.Col([
            html.Label(
                "Tier Filter",
                style={"fontWeight": "bold"}
            ),
            dcc.Dropdown(
                options=[
                    {"label": i, "value": i}
                    for i in sorted(df["tier"].dropna().unique())
                ],
                multi=True,
                id="tier-filter",
                placeholder="Select Tier"
            )
        ], width=6),

        dbc.Col([
            html.Label(
                "Health Status Filter",
                style={"fontWeight": "bold"}
            ),
            dcc.Dropdown(
                options=[
                    {"label": i, "value": i}
                    for i in sorted(df["health_status"].dropna().unique())
                ],
                multi=True,
                id="health-filter",
                placeholder="Select Health Status"
            )
        ], width=6)

    ]),

    html.Br(),

    # KPI ROW — rendered by callback
    dbc.Row(id="kpi-row", className="g-3"),

    html.Br(),

    dbc.Row([
        dbc.Col([dcc.Graph(id="health-chart")], width=6),
        dbc.Col([dcc.Graph(id="tier-chart")], width=6)
    ]),

    html.Br(),

    dbc.Row([
        dbc.Col([dcc.Graph(id="scatter-chart")])
    ]),

    html.Br(),

    html.H4(
        "Top Advertisers",
        style={"color": DARK_PURPLE, "fontWeight": "bold"}
    ),

    dash_table.DataTable(
        id="top-table",
        page_size=10,
        style_header={
            "backgroundColor": DARK_PURPLE,
            "color": WHITE,
            "fontWeight": "bold"
        },
        style_cell={
            "textAlign": "center",
            "padding": "10px"
        },
        style_table={"overflowX": "auto"}
    )

], fluid=True, style={"backgroundColor": BG, "minHeight": "100vh", "padding": "0 24px"})

# =====================================
# CALLBACK
# =====================================

@app.callback(
    [
        Output("kpi-row", "children"),
        Output("health-chart", "figure"),
        Output("tier-chart", "figure"),
        Output("scatter-chart", "figure"),
        Output("top-table", "data"),
        Output("top-table", "columns")
    ],
    [
        Input("tier-filter", "value"),
        Input("health-filter", "value")
    ]
)
def update_dashboard(selected_tier, selected_health):

    filtered_df = df.copy()

    if selected_tier:
        filtered_df = filtered_df[filtered_df["tier"].isin(selected_tier)]

    if selected_health:
        filtered_df = filtered_df[filtered_df["health_status"].isin(selected_health)]

    # ---- KPIs ----
    total_spend      = int(round(filtered_df["spend"].sum(), 0))
    total_sales      = int(round(filtered_df["sales"].sum(), 0))
    avg_roas         = round(filtered_df[roas_col].mean(), 2)
    at_risk_revenue  = int(round(
        filtered_df[filtered_df["health_status"] == "At Risk"]["spend"].sum(), 0
    ))

    kpis = [
        kpi_card("Total Spend",      f"₹ {total_spend:,}",     PURPLE,      "💰"),
        kpi_card("Total Sales",      f"₹ {total_sales:,}",     GREEN,       "📈"),
        kpi_card("Average ROAS",     f"{avg_roas:,.2f}x",      BLUE,        "🎯"),
        kpi_card("Revenue at Risk",  f"₹ {at_risk_revenue:,}", DARK_PURPLE, "⚠️"),
    ]

    # ---- Charts ----
    health_fig = px.pie(
        filtered_df,
        names="health_status",
        hole=0.6,
        title="Advertiser Health Distribution",
        color="health_status",
        color_discrete_map={
            "Healthy": GREEN,
            "Watch":   BLUE,
            "At Risk": DARK_PURPLE
        }
    )
    health_fig.update_layout(paper_bgcolor=WHITE, plot_bgcolor=WHITE)

    tier_df = (
        filtered_df
        .groupby("tier")["spend"]
        .sum()
        .reset_index()
    )
    tier_fig = px.bar(
        tier_df, x="tier", y="spend",
        title="Spend by Tier", color="tier"
    )
    tier_fig.update_layout(paper_bgcolor=WHITE, plot_bgcolor=WHITE)

    scatter_fig = px.scatter(
        filtered_df,
        x="spend", y=roas_col,
        color="health_status",
        size="sales",
        hover_data=["advertiser_id"],
        title="ROAS vs Spend"
    )
    scatter_fig.update_layout(paper_bgcolor=WHITE, plot_bgcolor=WHITE)

    # ---- Top 10 ----
    top10 = (
        filtered_df
        .groupby("advertiser_id")
        .agg({"spend": "sum", "sales": "sum", roas_col: "mean"})
        .reset_index()
        .sort_values("spend", ascending=False)
        .head(10)
    )
    top10[roas_col] = top10[roas_col].round(2)

    columns = [{"name": col, "id": col} for col in top10.columns]

    return (
        kpis,
        health_fig,
        tier_fig,
        scatter_fig,
        top10.to_dict("records"),
        columns
    )

# =====================================
# RUN APP
# =====================================

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=8050)

import pandas as pd
from dash import Dash, html, dcc, callback, Output, Input
import plotly.express as px
import dash_bootstrap_components as dbc
from datetime import date

data = {
    'order_id': range(1, 101),
    'order_date': pd.date_range(start='2023-01-01', periods=100, freq='D'),
    'category': ['Electronics', 'Office', 'Networking', 'Accessories'] * 25,
    'customer_id': [101, 102, 103, 104, 105] * 20,
    'price': [1000, 500, 1500, 200, 800] * 20,
    'quantity': [1, 2, 1, 5, 1] * 20
}
df = pd.DataFrame(data)

df['revenue'] = df['price'] * df['quantity']
df['order_date'] = pd.to_datetime(df['order_date'])

all_categories = sorted(df['category'].unique())

app = Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])
app.title = "Дашборд продаж (Pract5)"

app.layout = dbc.Container([
    html.H1("Аналитика продаж", className="text-center my-4"),

    dbc.Row([
        dbc.Col([
            html.Label("Период (даты):", className="fw-bold"),
            dcc.DatePickerRange(
                id='date-filter',
                min_date_allowed=df['order_date'].min().date(),
                max_date_allowed=df['order_date'].max().date(),
                start_date=df['order_date'].min().date(),
                end_date=df['order_date'].max().date()
            )
        ], width=6),
        dbc.Col([
            html.Label("Категории:", className="fw-bold"),
            dcc.Dropdown(
                id='category-filter',
                options=[{'label': cat, 'value': cat} for cat in all_categories],
                value=all_categories,
                multi=True
            )
        ], width=6)
    ], className="mb-4"),

    dbc.Row(id='kpi-row', className="mb-4", children=[
        dbc.Col(dbc.Card(dbc.CardBody([
            html.H4(id='kpi-revenue', className="card-title"),
            html.P("Общая выручка", className="card-text")
        ]))),
        dbc.Col(dbc.Card(dbc.CardBody([
            html.H4(id='kpi-check', className="card-title"),
            html.P("Средний чек", className="card-text")
        ]))),
        dbc.Col(dbc.Card(dbc.CardBody([
            html.H4(id='kpi-orders', className="card-title"),
            html.P("Количество заказов", className="card-text")
        ]))),
        dbc.Col(dbc.Card(dbc.CardBody([
            html.H4(id='kpi-clients', className="card-title"),
            html.P("Уникальных клиентов", className="card-text")
        ]))),
    ]),

    dbc.Row([
        dbc.Col(dcc.Graph(id='graph-category-revenue'), width=6),
        dbc.Col(dcc.Graph(id='graph-revenue-time'), width=6),
    ], className="mb-4"),

    dbc.Row([
        dbc.Col(dcc.Graph(id='graph-top-clients'), width=6),
        dbc.Col(dcc.Graph(id='graph-boxplot'), width=6),
    ])

], fluid=True)

@callback(
    [Output('kpi-revenue', 'children'),
     Output('kpi-check', 'children'),
     Output('kpi-orders', 'children'),
     Output('kpi-clients', 'children'),
     Output('graph-category-revenue', 'figure'),
     Output('graph-revenue-time', 'figure'),
     Output('graph-top-clients', 'figure'),
     Output('graph-boxplot', 'figure')],
    [Input('date-filter', 'start_date'),
     Input('date-filter', 'end_date'),
     Input('category-filter', 'value')]
)
def update_dashboard(start_date, end_date, selected_categories):
    filtered_df = df.copy()

    if start_date and end_date:
        filtered_df = filtered_df[
            (filtered_df['order_date'] >= pd.to_datetime(start_date)) &
            (filtered_df['order_date'] <= pd.to_datetime(end_date))
        ]

    if selected_categories:
        filtered_df = filtered_df[filtered_df['category'].isin(selected_categories)]

    if filtered_df.empty:
        return [
            "Нет данных", "Нет данных", "Нет данных", "Нет данных",
            px.bar(title="Нет данных для отображения"),
            px.line(title="Нет данных для отображения"),
            px.bar(title="Нет данных для отображения"),
            px.box(title="Нет данных для отображения")
        ]

    total_revenue = filtered_df['revenue'].sum()
    avg_check = round(filtered_df['revenue'].mean(), 0)
    total_orders = len(filtered_df)
    unique_clients = filtered_df['customer_id'].nunique()

    kpi_revenue_str = f"{total_revenue:,.0f} ₽"
    kpi_check_str = f"{avg_check:,.0f} ₽"
    kpi_orders_str = f"{total_orders}"
    kpi_clients_str = f"{unique_clients}"

    fig_cat = px.bar(
        filtered_df.groupby('category')['revenue'].sum().reset_index(),
        x='category', y='revenue', title="Выручка по категориям", color='category'
    )

    df_daily = filtered_df.groupby('order_date')['revenue'].sum().reset_index()
    fig_daily = px.line(df_daily, x='order_date', y='revenue', title="Динамика выручки по дням")

    df_clients = filtered_df.groupby('customer_id')['revenue'].sum().reset_index()
    df_clients = df_clients.sort_values('revenue', ascending=False).head(10)
    fig_clients = px.bar(df_clients, x='customer_id', y='revenue', title="Топ-10 клиентов")

    fig_box = px.box(filtered_df, x='category', y='revenue', title="Распределение выручки по категориям")

    return kpi_revenue_str, kpi_check_str, kpi_orders_str, kpi_clients_str, fig_cat, fig_daily, fig_clients, fig_box

if __name__ == '__main__':
    app.run(debug=True, port=8051)
import pandas as pd
import dash
from dash import html, dcc
from dash.dependencies import Input, Output
import plotly.express as px

spacex_df = pd.read_csv("https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/IBM-DS0321EN-SkillsNetwork/datasets/spacex_launch_dash.csv")
max_payload = spacex_df['Payload Mass (kg)'].max()
min_payload = spacex_df['Payload Mass (kg)'].min()
sites = sorted(spacex_df['Launch Site'].unique())

app = dash.Dash(__name__)
app.layout = html.Div(children=[
    html.H1('SpaceX Launch Records Dashboard', style={'textAlign': 'center', 'color': '#503D36', 'font-size': 40}),
    dcc.Dropdown(id='site-dropdown', options=[{'label': 'All Sites', 'value': 'ALL'}] + [{'label': s, 'value': s} for s in sites],
                 value='ALL', placeholder='Select a Launch Site here', searchable=True),
    html.Br(),
    html.Div(dcc.Graph(id='success-pie-chart')),
    html.Br(),
    html.P("Payload range (Kg):"),
    dcc.RangeSlider(id='payload-slider', min=0, max=10000, step=1000,
                    marks={i: str(i) for i in range(0, 10001, 2500)}, value=[min_payload, max_payload]),
    html.Div(dcc.Graph(id='success-payload-scatter-chart')),
])

@app.callback(Output('success-pie-chart', 'figure'), Input('site-dropdown', 'value'))
def get_pie_chart(site):
    if site == 'ALL':
        return px.pie(spacex_df, values='class', names='Launch Site', title='Total Success Launches by Site')
    counts = spacex_df[spacex_df['Launch Site'] == site]['class'].value_counts().reset_index()
    return px.pie(counts, values='count', names='class', title=f'Total Success Launches for site {site}')

@app.callback(Output('success-payload-scatter-chart', 'figure'),
              [Input('site-dropdown', 'value'), Input('payload-slider', 'value')])
def get_scatter_chart(site, payload_range):
    low, high = payload_range
    df = spacex_df[spacex_df['Payload Mass (kg)'].between(low, high)]
    title = 'Correlation between Payload and Success for all Sites'
    if site != 'ALL':
        df = df[df['Launch Site'] == site]
        title = f'Correlation between Payload and Success for {site}'
    return px.scatter(df, x='Payload Mass (kg)', y='class', color='Booster Version Category', title=title)

if __name__ == '__main__':
    app.run()

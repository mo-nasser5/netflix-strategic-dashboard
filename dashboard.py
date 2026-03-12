import pandas as pd
import dash
from dash import dcc, html
import plotly.express as px
from collections import Counter

# 1. تجهيز البيانات بنفس طريقتك بالظبط
df = pd.read_csv('netflix_titles.csv')
df['country'] = df['country'].fillna('Unknown')
df['director'] = df['director'].fillna('Unknown')
df['date_added'] = pd.to_datetime(df['date_added'].str.strip())
df['year_added'] = df['date_added'].dt.year

movies_df = df[df['type'] == 'Movie'].copy()
movies_df['duration_min'] = movies_df['duration'].str.extract(r'(\d+)').astype(float).fillna(0)

# 2. بناء كل جراف ظهر في الصور (10 جرافات)

# جراف 1: Content Growth Trend (Area Chart) - [Screenshot 152]
yearly_growth = df.groupby('year_added').size().reset_index(name='Count')
fig_area = px.area(yearly_growth, x='year_added', y='Count', title='Content Growth Trend Over Years')
fig_area.update_traces(line_color="#092EE5")

# جراف 2: Movies vs TV Shows Trend (Line) - [Screenshot 153]
yearly_content = df.groupby(['release_year', 'type']).size().reset_index(name='Total')
fig_line = px.line(yearly_content[yearly_content['release_year'] > 2000], 
                   x="release_year", y="Total", color='type',
                   title='Content Release Trend: Movies vs TV Shows',
                   color_discrete_map={'Movie': '#0944E5', 'TV Show': '#000000'})

# جراف 3: Distribution of Ratings (Bar) - [Screenshot 154]
rating_counts = df['rating'].value_counts().reset_index()
rating_counts.columns = ['Rating', 'Count']
fig_rating_bar = px.bar(rating_counts, x='Rating', y='Count', title='Distribution of Content Ratings',
                        color='Count', color_continuous_scale='blues')

# جراف 4: Top 10 Genres (Donut) - [Screenshot 155]
genres = ", ".join(df['listed_in']).split(", ")
genre_counts = Counter(genres)
top_genres = pd.DataFrame(genre_counts.most_common(10), columns=['Genre', 'Count'])
fig_genres = px.pie(top_genres, values='Count', names='Genre', hole=0.4, 
                    title='Top 10 Content Genres', color_discrete_sequence=px.colors.sequential.Blues_r)

# جراف 5: Detailed Movie Durations (Histogram) - [Screenshot 156]
avg_dur = movies_df['duration_min'].mean()
fig_hist = px.histogram(movies_df, x="duration_min", nbins=60, title='Detailed Distribution of Movie Durations',
                        color_discrete_sequence=["#1E00FF"], opacity=0.8)
fig_hist.add_vline(x=avg_dur, line_dash="dash", line_color="orange", annotation_text=f"Avg: {avg_dur:.1f} min")

# جراف 6: Average Movie Duration Over Years (Scatter) - [Screenshot 157]
duration_trend = movies_df.groupby('release_year')['duration_min'].mean().reset_index()
fig_scatter = px.scatter(duration_trend, x="release_year", y="duration_min", trendline="ols",
                         title='Average Movie Duration Over the Years', color_discrete_sequence=["#001EFF"])

# جراف 7: Top 10 Directors (Horizontal Bar) - [Screenshot 159]
top_directors = df[df['director'] != 'Unknown']['director'].value_counts().head(10).reset_index()
top_directors.columns = ['Director', 'Count']
fig_directors = px.bar(top_directors, x='Count', y='Director', orientation='h', title='Top 10 Directors',
                       color='Count', color_continuous_scale='Blues')

# جراف 8: Rating Distribution (Sunburst) - [Screenshot 160]
rating_type = df.groupby(['type', 'rating']).size().reset_index(name='Count')
fig_sunburst = px.sunburst(rating_type, path=['type', 'rating'], values='Count',
                           title='Rating Distribution: Movies vs TV Shows', color='Count', color_continuous_scale='GnBu')

# جراف 9: Netflix Content Pie (Main) - [Screenshot 150]
type_counts = df['type'].value_counts().reset_index()
type_counts.columns = ['Type', 'Count']
fig_pie_main = px.pie(type_counts, values='Count', names='Type', hole=0.4, title='Netflix Content: Movies vs TV Shows',
                      color_discrete_sequence=['#2823C0', '#221F1F'])

# جراف 10: Top 10 Countries (Horizontal Bar) - [Screenshot 151]
top_countries = df['country'].value_counts().head(10).reset_index()
top_countries.columns = ['Country', 'Total']
fig_countries = px.bar(top_countries, x='Total', y='Country', orientation='h', title='Top 10 Countries Producing Content',
                       color='Total', color_continuous_scale='blues')

# توحيد الـ Theme لكل الجرافات للأسود
for f in [fig_area, fig_line, fig_rating_bar, fig_genres, fig_hist, fig_scatter, fig_directors, fig_sunburst, fig_pie_main, fig_countries]:
    f.update_layout(template='plotly_dark')

# 3. تصميم واجهة الـ Dashboard (Layout)
app = dash.Dash(__name__)
app.layout = html.Div(style={'backgroundColor': '#111111', 'padding': '20px'}, children=[
    html.H1("Netflix Full Strategic Analytics Dashboard", style={'textAlign': 'center', 'color': 'white', 'marginBottom': '30px'}),
    
    # صف 1
    html.Div([
        html.Div([dcc.Graph(figure=fig_pie_main)], style={'width': '33%', 'display': 'inline-block'}),
        html.Div([dcc.Graph(figure=fig_line)], style={'width': '33%', 'display': 'inline-block'}),
        html.Div([dcc.Graph(figure=fig_area)], style={'width': '33%', 'display': 'inline-block'}),
    ]),
    
    # صف 2
    html.Div([
        html.Div([dcc.Graph(figure=fig_genres)], style={'width': '33%', 'display': 'inline-block'}),
        html.Div([dcc.Graph(figure=fig_sunburst)], style={'width': '33%', 'display': 'inline-block'}),
        html.Div([dcc.Graph(figure=fig_rating_bar)], style={'width': '33%', 'display': 'inline-block'}),
    ]),
    
    # صف 3
    html.Div([
        html.Div([dcc.Graph(figure=fig_countries)], style={'width': '50%', 'display': 'inline-block'}),
        html.Div([dcc.Graph(figure=fig_directors)], style={'width': '50%', 'display': 'inline-block'}),
    ]),
    
    # صف 4
    html.Div([
        html.Div([dcc.Graph(figure=fig_hist)], style={'width': '50%', 'display': 'inline-block'}),
        html.Div([dcc.Graph(figure=fig_scatter)], style={'width': '50%', 'display': 'inline-block'}),
    ])
])

if __name__ == '__main__':
    app.run(debug=True)
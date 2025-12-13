import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import ipywidgets as widgets
from IPython.display import display, clear_output, HTML
import warnings

# --- Configuration ---
warnings.filterwarnings('ignore')

# --- CSS Styling ---
try:
    with open('../assets/styles/dashboard.css', 'r') as f:
        style_css = f.read()
    display(HTML(f'<style>{style_css}</style>'))
except FileNotFoundError:
    print("⚠️ Warning: Stylesheet not found in ../assets/styles/")

# --- Data Loading ---
data_loaded = False
try:
    df = pd.read_csv('../data/processed_data_full.csv')
    df['Date'] = pd.to_datetime(df['Date'])
    df_avg_cpi = pd.read_csv('../data/summary_avg_cpi.csv')
    df_growth = pd.read_csv('../data/summary_mom_growth.csv')
    df_regional_avg = pd.read_csv('../data/summary_regional_avg.csv')
    data_loaded = True
except FileNotFoundError:
    print("🚨 DATA UNAVAILABLE: One or more required data files were not found.")
    data_loaded = False
    
    # Create Dummy Data to prevent crash if files are missing
    df = pd.DataFrame({
        'Region': ['NCR', 'NCR', 'Region I', 'Region I'], 
        'Commodity_Name': ['Rice', 'Corn', 'Rice', 'Corn'], 
        'CPI': [100, 105, 102, 108], 
        'Date': [pd.Timestamp('2023-01-01'), pd.Timestamp('2023-01-01'), pd.Timestamp('2023-01-01'), pd.Timestamp('2023-01-01')], 
        'Commodity_Code': ['01', '01', '01', '01'], 
        'Month_Num': [1, 1, 1, 1]
    })
    df_growth = pd.DataFrame({'Region': ['NCR'], 'Commodity_Name': ['Rice'], 'MoM_Growth': [0.05]})
    df_avg_cpi = pd.DataFrame({'Region': ['NCR'], 'Commodity_Name': ['Rice'], 'Average_CPI': [100.0]})
    df_regional_avg = pd.DataFrame({'Region': ['NCR'], 'Overall_Average_CPI': [100.0]})

# --- Widget Setup ---

info_html = """
<div class='info-box'>
    <b>CPI Base Year Reference:</b> 2018 = 100 (A CPI of 120 means a 20% increase from 2018).<br>
    <b>CPI Categories:</b> 
    <b>01</b>: Food/Non-Alc Bev | 
    <b>02</b>: Alcohol/Tobacco | 
    <b>05</b>: Household Equip | 
    <b>11</b>: Restaurants/Misc.
</div>
"""
info_widget = widgets.HTML(value=info_html)

# Dropdowns
region_options = sorted(df['Region'].unique())
commodity_options = sorted(df['Commodity_Name'].unique())

region_dropdown = widgets.Dropdown(
    options=region_options, 
    value=region_options[0] if len(region_options) > 0 else None,
    description='Region:', 
    style={'description_width': 'initial'},
    layout=widgets.Layout(width='auto', flex='1 1 300px')
)
commodity_dropdown = widgets.Dropdown(
    options=commodity_options, 
    value=commodity_options[0] if len(commodity_options) > 0 else None,
    description='Commodity:', 
    style={'description_width': 'initial'},
    layout=widgets.Layout(width='auto', flex='1 1 300px')
)

# Date & CPI Sliders
date_options = [(d.strftime('%b %Y'), d) for d in sorted(df['Date'].unique())]
# Handle case where date options might be empty or single
if len(date_options) > 1:
    index_range = (0, len(date_options) - 1)
else:
    index_range = (0, 0)

date_picker = widgets.SelectionRangeSlider(
    options=date_options if date_options else [('No Data', pd.Timestamp.now())],
    index=index_range,
    description='Period:',
    style={'description_width': 'initial'},
    layout=widgets.Layout(width='auto', flex='1 1 45%')
)

cpi_slider = widgets.FloatRangeSlider(
    value=[df['CPI'].min(), df['CPI'].max()],
    min=df['CPI'].min(), max=df['CPI'].max(), step=0.1,
    description='CPI Range:',
    style={'description_width': 'initial'},
    layout=widgets.Layout(width='auto', flex='1 1 45%')
)

# Buttons
apply_button = widgets.Button(
    description='Apply Filters', 
    button_style='primary',
    icon='filter',
    layout=widgets.Layout(width='auto', flex='1 1 150px')
)
apply_button.style.button_color = '#001f3f'

reset_button = widgets.Button(
    description='Reset View', 
    button_style='', 
    icon='refresh',
    layout=widgets.Layout(width='auto', flex='1 1 150px')
)
reset_button.style.button_color = '#7f8c8d'

# Chart Toggles
chart_type_dropdown = widgets.ToggleButtons(
    options=[
        'Line Chart',       # Time Series
        'Bar Chart',        # Comparative
        'Donut Chart',      # Composition
        'Box Plot',         # Distribution
        'Scatter Plot',     # Relationship
        'Regional Ranking'  # Geospatial Proxy
    ],
    value='Line Chart',
    description='',
    button_style='',
    tooltips=['Trend over time', 'Compare items', 'Part of whole', 'Distribution stats', 'Correlation', 'Intensity Matrix', 'Geo Ranking'],
    style={'button_width': 'auto'},
    layout=widgets.Layout(width='100%', display='flex', justify_content='center', flex_wrap='wrap')
)

output_visuals = widgets.Output()

# --- Dashboard Logic ---

def update_dashboard(change=None):
    with output_visuals:
        clear_output(wait=True)
        
        # Capture Inputs
        region = region_dropdown.value
        item = commodity_dropdown.value
        
        # Handle date picker safely
        try:
            start_date, end_date = date_picker.value
        except (ValueError, TypeError):
             # Fallback if date picker has issues (e.g., single value)
             start_date = df['Date'].min()
             end_date = df['Date'].max()

        cpi_min, cpi_max = cpi_slider.value
        chart = chart_type_dropdown.value
        
        # Filter Data
        mask = (
            (df['Region'] == region) &
            (df['Commodity_Name'] == item) &
            (df['Date'] >= start_date) &
            (df['Date'] <= end_date) &
            (df['CPI'] >= cpi_min) &
            (df['CPI'] <= cpi_max)
        )
        filtered_df = df[mask]
        
        # Broad filter for charts that need more context
        broad_mask = (df['Region'] == region) & (df['Date'] >= start_date) & (df['Date'] <= end_date)
        broad_df = df[broad_mask]

        if filtered_df.empty and chart in ['Line Chart', 'Scatter Plot']:
             display(HTML(f"<div class='alert alert-warning' style='color: #856404; background-color: #fff3cd; padding: 10px; border: 1px solid #ffeeba;'>⚠️ No specific data for <b>{item}</b> found. Try widening the Date or CPI filters.</div>"))
             return

        # Calculate KPIs
        avg_cpi = filtered_df['CPI'].mean() if not filtered_df.empty else 0
        std_cpi = filtered_df['CPI'].std() if not filtered_df.empty else 0
        median_cpi = filtered_df['CPI'].median() if not filtered_df.empty else 0
        
        # Get MoM from summary or calc on fly
        try:
            mom_val = df_growth[(df_growth['Region'] == region) & (df_growth['Commodity_Name'] == item)]['MoM_Growth'].values[0]
        except:
            mom_val = 0.0

        # Render KPIs
        kpi_html = f"""
        <div class="kpi-container">
            <div class="kpi-card"><div class="kpi-value">{avg_cpi:.2f}</div><div class="kpi-label">Average CPI</div></div>
            <div class="kpi-card"><div class="kpi-value">{mom_val:+.2%}</div><div class="kpi-label">MoM Growth</div></div>
            <div class="kpi-card"><div class="kpi-value">{median_cpi:.2f}</div><div class="kpi-label">Median CPI</div></div>
            <div class="kpi-card"><div class="kpi-value">{std_cpi:.3f}</div><div class="kpi-label">Volatility (Std Dev)</div></div>
        </div>
        """
        display(HTML(kpi_html))

        # Render Charts
        fig = None
        
        if chart == 'Line Chart':
            # Time Series Analysis
            fig = px.line(filtered_df, x='Date', y='CPI', title=f"Time Series: {item} Price Trend in {region}", 
                          markers=True, color_discrete_sequence=['#001f3f'])

        elif chart == 'Bar Chart':
            # Comparative Analysis (Top 10 items in region)
            top_items = broad_df.groupby('Commodity_Name')['CPI'].mean().nlargest(10).reset_index()
            fig = px.bar(top_items, x='Commodity_Name', y='CPI', title=f"Comparative: Top 10 High-Cost Items in {region}",
                         color='CPI', color_continuous_scale='Blues')

        elif chart == 'Donut Chart':
            # Composition Analysis
            df_comp = broad_df.copy()
            df_comp['Category_Group'] = df_comp['Commodity_Code'].astype(str).str[:2] # Group by prefix
            comp_sum = df_comp.groupby('Category_Group')['CPI'].mean().reset_index()
            fig = px.pie(comp_sum, names='Category_Group', values='CPI', hole=0.5, 
                         title=f"Composition: CPI Distribution by Category Code in {region}",
                         color_discrete_sequence=px.colors.sequential.RdBu)

        elif chart == 'Box Plot':
            # Distribution Analysis
            # Show distribution of THIS item across ALL regions to see outliers
            item_all_regions = df[df['Commodity_Name'] == item]
            fig = px.box(item_all_regions, x='Region', y='CPI', title=f"Distribution: {item} Variance Across Regions",
                         color='Region', color_discrete_sequence=px.colors.qualitative.Safe)

        elif chart == 'Scatter Plot':
            # Relationship Analysis
            # Relationship between Month index and CPI (Seasonality check)
            fig = px.scatter(filtered_df, x='Month_Num', y='CPI', size='CPI', color='CPI',
                             title=f"Relationship: Seasonality Check for {item}",
                             labels={'Month_Num': 'Month of Year'}, color_continuous_scale='Viridis')

        elif chart == 'Regional Ranking':
            # Geospatial Proxy
            rank_df = df_regional_avg.sort_values('Overall_Average_CPI', ascending=True)
            fig = px.bar(rank_df, y='Region', x='Overall_Average_CPI', orientation='h',
                         title="Geospatial Proxy: Regional Inflation Rankings",
                         text_auto='.1f', color='Overall_Average_CPI', color_continuous_scale='Cividis')
            
        if fig:
            fig.update_layout(
                template="plotly_white",
                autosize=True,
                height=450,
                margin=dict(l=20, r=20, t=60, b=20),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font={'family': "Segoe UI", 'color': "#2c3e50"}
            )
            fig.show(config={'responsive': True})

def reset_filters(b):
    if len(region_options) > 0:
        region_dropdown.value = region_options[0]
    if len(commodity_options) > 0:
        commodity_dropdown.value = commodity_options[0]
    if len(date_options) > 1:
        date_picker.index = (0, len(date_options) - 1)
    cpi_slider.value = [df['CPI'].min(), df['CPI'].max()]
    chart_type_dropdown.value = 'Line Chart'
    update_dashboard()

apply_button.on_click(update_dashboard)
reset_button.on_click(reset_filters)

# --- Final Layout Assembly ---

header = widgets.HTML("<div class='header-bar'><h3 class='header-title'>Philippine CPI Analytics Dashboard</h3></div>")

controls_row_1 = widgets.Box([region_dropdown, commodity_dropdown], 
                             layout=widgets.Layout(display='flex', flex_flow='row wrap', width='100%', gap='10px'))

controls_row_2 = widgets.Box([date_picker, cpi_slider], 
                             layout=widgets.Layout(display='flex', flex_flow='row wrap', width='100%', gap='10px'))

controls_row_3 = widgets.Box([apply_button, reset_button], 
                             layout=widgets.Layout(display='flex', flex_flow='row wrap', width='100%', gap='10px', justify_content='flex-end'))

controls_container = widgets.VBox([
    widgets.HTML("<b>🔍 Filter Controls</b>"),
    controls_row_1, 
    widgets.Box([widgets.Label("")], layout=widgets.Layout(height='5px')),
    controls_row_2,
    widgets.Box([widgets.Label("")], layout=widgets.Layout(height='10px')),
    controls_row_3,
    widgets.HTML("<hr style='border: 0; border-top: 1px solid #eee; margin: 15px 0;'>"),
    widgets.Label("Select Visualization Type:"),
    chart_type_dropdown
])
controls_container.add_class('control-panel')

dashboard = widgets.VBox(
    [header, info_widget, controls_container, output_visuals],
    layout=widgets.Layout(width='100%', max_width='1200px', margin='0 auto')
)

display(dashboard)

# Initialize
if data_loaded or not df.empty:
    update_dashboard()
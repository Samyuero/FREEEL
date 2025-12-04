import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import ipywidgets as widgets
from IPython.display import display, clear_output, Markdown

# --- CPI Base Year Note (Top of Dashboard) ---
display(Markdown("""
## ℹ️ CPI Base Year Reference
Consumer Price Index (CPI) values are expressed relative to **2018 = 100**

This means:
- **2018** is the baseline year.
- A CPI of 120 in 2025 means prices increased **20% compared to 2018**.
- All commodity groups (Food, Alcohol/Tobacco, Household, Restaurants, etc.) follow this same base.

## ℹ️ CPI Composition Category
The first two digits of the Commodity Code represent the main category:
- 01: Food and Non-Alcoholic Beverages
- 02: Alcoholic Beverages and Tobacco
- 05: Furnishings, Household Equipment, and Routine Household Maintenance
- 11: Restaurants and Miscellaneous Goods and Services
"""))


# --- Flag to check if data loaded successfully ---
data_loaded = False

# 1. Load Processed Data and Summary Metrics
try:
    df = pd.read_csv('processed_data_full.csv')
    df['Date'] = pd.to_datetime(df['Date'])

    df_avg_cpi = pd.read_csv('summary_avg_cpi.csv')
    df_growth = pd.read_csv('summary_mom_growth.csv')
    df_regional_avg = pd.read_csv('summary_regional_avg.csv')

    data_loaded = True

except FileNotFoundError:
    df = pd.DataFrame({'Region': ['No Data Loaded'], 'Commodity_Name': ['No Data Loaded'], 'CPI': [0], 'Date': [pd.NaT], 'Commodity_Code': ['NA'], 'Month_Num': [0]})
    df_avg_cpi = pd.DataFrame({'Region': ['No Data Loaded'], 'Commodity_Name': ['No Data Loaded'], 'Average_CPI': [0]})
    df_growth = pd.DataFrame({'Region': ['No Data Loaded'], 'Commodity_Name': ['No Data Loaded'], 'MoM_Growth': [0]})
    df_regional_avg = pd.DataFrame({'Region': ['No Data Loaded'], 'Overall_Average_CPI': [0]})
    display(Markdown("## 🚨 DATA UNAVAILABLE 🚨"))
    print("One or more required data files were not found. Please fix the file location to proceed.")

# --- 2. Setup Interactive Widgets ---
region_options = sorted(df['Region'].unique())
commodity_options = sorted(df['Commodity_Name'].unique())
date_range = (df['Date'].min(), df['Date'].max()) if data_loaded else (pd.Timestamp('2025-01-01'), pd.Timestamp('2025-10-01'))

region_dropdown = widgets.Dropdown(options=region_options, description='Region:', layout=widgets.Layout(width='250px'))
commodity_dropdown = widgets.Dropdown(options=commodity_options, description='Item:', layout=widgets.Layout(width='250px'))
date_picker = widgets.SelectionRangeSlider(
    options=[(d.strftime('%b %Y'), d) for d in sorted(df['Date'].unique())],
    index=(0, len(df['Date'].unique()) - 1),
    description='Date Range:',
    layout=widgets.Layout(width='500px')
)
cpi_slider = widgets.FloatRangeSlider(
    value=[df['CPI'].min(), df['CPI'].max()],
    min=df['CPI'].min(),
    max=df['CPI'].max(),
    step=0.5,
    description='CPI Range:',
    layout=widgets.Layout(width='500px')
)
chart_type_dropdown = widgets.ToggleButtons(
    options=[
        'Line Chart', 'Bar Chart', 'Donut Chart', 'Box Plot',
        'Scatter Plot', 'Regional Ranking'
    ],
    description='Chart:',
    button_style='info',
    layout=widgets.Layout(width='100%')
)
apply_button = widgets.Button(description='Apply Filters', button_style='success')
reset_button = widgets.Button(description='Reset', button_style='warning')
output = widgets.Output()

# --- 3. Define Dashboard Logic ---
def update_dashboard(change=None):
    with output:
        clear_output(wait=True)

        if not data_loaded:
            display(Markdown("## ⚠️ Dashboard Data Not Loaded ⚠️"))
            return

        region = region_dropdown.value
        item = commodity_dropdown.value
        start_date, end_date = date_picker.value
        cpi_min, cpi_max = cpi_slider.value
        chart = chart_type_dropdown.value

        filtered_df = df[
            (df['Region'] == region) &
            (df['Commodity_Name'] == item) &
            (df['Date'] >= start_date) &
            (df['Date'] <= end_date) &
            (df['CPI'] >= cpi_min) &
            (df['CPI'] <= cpi_max)
        ]

        if filtered_df.empty:
            display(Markdown(f"### ⚠️ No data for {item} in {region} within selected filters."))
            return

        avg_cpi = filtered_df['CPI'].mean()
        std_cpi = filtered_df['CPI'].std()
        median_cpi = filtered_df['CPI'].median()
        outliers = filtered_df[filtered_df['CPI'] > avg_cpi + 2 * std_cpi]

        mom_growth = df_growth[
            (df_growth['Region'] == region) & 
            (df_growth['Commodity_Name'] == item)
        ]['MoM_Growth'].iloc[0] if not df_growth.empty else 0.0

        display(Markdown(f"""
        ### 📊 Key Metrics for **{item}** in **{region}**
        | Metric | Value |
        |--------|--------|
        | **Average CPI** | {avg_cpi:.2f} |
        | **Median CPI** | {median_cpi:.2f} |
        | **Std Dev** | {std_cpi:.2f} |
        | **MoM Growth** | {mom_growth:.2%} |
        | **Outliers Detected** | {len(outliers)} |
        """))

        # --- Visualizations ---
        if chart == 'Line Chart':
            fig = px.line(filtered_df, x='Date', y='CPI', title=f"CPI Trend: {item} in {region}", markers=True)
        elif chart == 'Bar Chart':
            top_items = df_avg_cpi[df_avg_cpi['Region'] == region].nlargest(10, 'Average_CPI')
            fig = px.bar(top_items, x='Commodity_Name', y='Average_CPI', title=f"Top 10 CPI Items in {region}")
        elif chart == 'Donut Chart':
            df_comp = df[df['Region'] == region].copy()
            df_comp['Category'] = df_comp['Commodity_Code'].str[:2]
            comp_sum = df_comp.groupby('Category')['CPI'].mean().reset_index()
            fig = px.pie(comp_sum, names='Category', values='CPI', hole=0.4, title=f"CPI Composition in {region}")
        elif chart == 'Box Plot':
            df_box = df[df['Commodity_Name'] == item]
            fig = px.box(df_box, x='Region', y='CPI', title=f"CPI Distribution for {item}")
        elif chart == 'Scatter Plot':
            merged = pd.merge(filtered_df, df_regional_avg, on='Region', how='left')
            fig = px.scatter(merged, x='Month_Num', y='CPI', size='Overall_Average_CPI', color='Region',
                             title=f"{item} CPI vs. Regional Average", hover_data=['Date'])
        elif chart == 'Regional Ranking':
            sorted_avg = df_regional_avg.sort_values('Overall_Average_CPI', ascending=False)
            fig = px.bar(sorted_avg, x='Region', y='Overall_Average_CPI', color='Overall_Average_CPI',
                         title="Regional CPI Ranking", color_continuous_scale='Plasma')

        fig.update_layout(margin=dict(t=50, b=50), height=500)
        fig.show()

def reset_filters(b):
    region_dropdown.value = region_options[0]
    commodity_dropdown.value = commodity_options[0]
    date_picker.index = (0, len(df['Date'].unique()) - 1)
    cpi_slider.value = [df['CPI'].min(), df['CPI'].max()]
    chart_type_dropdown.value = 'Line Chart'

apply_button.on_click(update_dashboard)
reset_button.on_click(reset_filters)

# --- 4. Display Layout ---
display(Markdown("## 📈 Interactive CPI Dashboard"))
display(Markdown("---"))

filters = widgets.VBox([
    widgets.HBox([region_dropdown, commodity_dropdown]),
    date_picker,
    cpi_slider,
    chart_type_dropdown,
    widgets.HBox([apply_button, reset_button])
])

dashboard = widgets.VBox([filters, output])
display(dashboard)

if data_loaded:
    update_dashboard()


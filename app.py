import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from analytics_engine import McdonaldsAnalyzer

# --- Page Config ---
st.set_page_config(
    page_title="McDonald's Sales Analytics",
    page_icon="🍔",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Custom CSS for Branding ---
st.markdown("""
<style>
    /* McDonald's Colors: Red #DA291C, Yellow #FFC72C */
    .stApp {
        background-color: #f8f9fa;
    }
    .main-header {
        color: #DA291C;
        text-align: center;
        font-family: 'Helvetica Neue', sans-serif;
        font-weight: 800;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: white;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 2px 2px 10px rgba(0,0,0,0.1);
        text-align: center;
        border-top: 5px solid #FFC72C;
    }
    .metric-title {
        color: #555;
        font-size: 1.1rem;
        margin-bottom: 5px;
    }
    .metric-value {
        color: #DA291C;
        font-size: 2rem;
        font-weight: bold;
    }
    .stButton>button {
        background-color: #DA291C;
        color: white;
        font-weight: bold;
        border-radius: 20px;
        border: none;
    }
    .stButton>button:hover {
        background-color: #b91d12;
        color: #FFC72C;
    }
</style>
""", unsafe_allow_html=True)

# --- Header ---
st.markdown("<h1 class='main-header'>🍔 McDonald's Sales & Customer Analytics Dashboard</h1>", unsafe_allow_html=True)

# --- Sidebar Data Source ---
st.sidebar.header("📂 Data Source")
uploaded_file = st.sidebar.file_uploader("Upload Sales Data (CSV)", type="csv")

# --- Load Data ---
@st.cache_data
def load_and_process_data(file_input):
    # Determine source: uploaded file or default
    source = file_input if file_input is not None else "mcd_store_sales_raw.csv"
    
    analyzer = McdonaldsAnalyzer(filepath=source)
    # Check if default file exists if no upload
    if file_input is None:
        try:
            pd.read_csv(source).head(1) # Quick check
        except FileNotFoundError:
            return None, None
            
    analyzer.load_data()
    df = analyzer.clean_data()
    df = analyzer.feature_engineering()
    return df, analyzer

try:
    df_full, analyzer = load_and_process_data(uploaded_file)
    
    if df_full is None:
        st.warning("⚠️ Default dataset not found. Please upload a CSV file to proceed.")
        st.stop()
        
except Exception as e:
    st.error(f"Error loading data: {e}. Please ensure the file format is correct.")
    st.stop()

# --- Sidebar Filters ---
st.sidebar.header("🍟 Analytics Filters")

# Filter: Date Range
min_date = df_full['Order_Date'].min()
max_date = df_full['Order_Date'].max()
date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# Filter: Region
regions = ["All"] + list(df_full['Region'].unique())
selected_region = st.sidebar.selectbox("Select Region", regions)

# Filter: Channel
channels = ["All"] + list(df_full['Channel'].unique())
selected_channel = st.sidebar.selectbox("Select Channel", channels)

# Apply Filters
df_filtered = df_full.copy()
start_date, end_date = date_range if isinstance(date_range, tuple) and len(date_range) == 2 else (min_date, max_date)
df_filtered = df_filtered[(df_filtered['Order_Date'] >= pd.to_datetime(start_date)) & (df_filtered['Order_Date'] <= pd.to_datetime(end_date))]

if selected_region != "All":
    df_filtered = df_filtered[df_filtered['Region'] == selected_region]

if selected_channel != "All":
    df_filtered = df_filtered[df_filtered['Channel'] == selected_channel]

# Update Analyzer with filtered data for KPI calc
analyzer.df = df_filtered 
kpis = analyzer.get_kpis()

# --- KPI Section ---
col1, col2, col3, col4 = st.columns(4)

def metric_card(title, value, col):
    with col:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">{title}</div>
            <div class="metric-value">{value}</div>
        </div>
        """, unsafe_allow_html=True)

metric_card("Total Revenue", f"₹{kpis['Total Revenue']:,.0f}", col1)
metric_card("Total Orders", f"{kpis['Total Orders']:,}", col2)
metric_card("Avg Order Value", f"₹{kpis['AOV']:.1f}", col3)
metric_card("Units Sold", f"{kpis['Total Items Sold']:,}", col4)

st.markdown("---")

# --- Tabs for Analysis ---
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📈 Overview", 
    "🍔 Menu Performance", 
    "🌍 Regional & Store", 
    "👥 Customer & Channel",
    "🎟️ Promo Effectiveness" 
])

# --- Tab 1: Overview ---
with tab1:
    st.subheader("Sales Trends")
    
    # Revenue over time
    daily_sales = df_filtered.groupby('Order_Date')['Revenue_INR'].sum().reset_index()
    fig_line = px.line(daily_sales, x='Order_Date', y='Revenue_INR', title='Daily Revenue Trend', color_discrete_sequence=['#DA291C'])
    st.plotly_chart(fig_line, use_container_width=True)

    # Hourly Heatmap
    st.subheader("Operational Heatmap: Revenue by Hour")
    hourly_sales = df_filtered.groupby('Order_Hour')['Revenue_INR'].sum().reset_index()
    fig_bar = px.bar(hourly_sales, x='Order_Hour', y='Revenue_INR', title='Peak Revenue Hours', color='Revenue_INR', color_continuous_scale='Reds')
    st.plotly_chart(fig_bar, use_container_width=True)

# --- Tab 2: Menu Performance ---
with tab2:
    st.subheader("Menu Intelligence Scoring")
    
    menu_scores = analyzer.menu_performance_scoring()
    
    col_a, col_b = st.columns([2, 1])
    
    with col_a:
        # Scatter Plot - Volume vs Revenue
        fig_scatter = px.scatter(
            menu_scores, 
            x='Quantity', 
            y='Revenue_INR', 
            size='Score', 
            color='Rating',
            hover_name='Menu_Item',
            title='Menu Matrix: Volume vs Revenue (Size = Score)',
            color_continuous_scale='RdYlGn'
        )
        st.plotly_chart(fig_scatter, use_container_width=True)
    
    with col_b:
        st.markdown("#### Top 5 'Hero' Items")
        st.dataframe(menu_scores[['Menu_Item', 'Score', 'Rating']].head(5).style.background_gradient(cmap='Reds'))
        
        st.markdown("#### Bottom 5 'Risk' Items")
        st.dataframe(menu_scores[['Menu_Item', 'Score', 'Rating']].tail(5).style.background_gradient(cmap='Blues'))

# --- Tab 3: Regional Analysis ---
with tab3:
    st.subheader("Regional Performance (ANOVA)")
    
    # ANOVA Test
    anova_res = analyzer.regional_variance_anova()
    if anova_res:
        st.markdown(f"**ANOVA p-value:** `{anova_res['p_value']:.4f}`")
        if anova_res['significant']:
            st.success("🚨 Statistically significant difference in revenue per store between regions. Regional strategies required!")
        else:
            st.info("No significant revenue difference detected across regions. Uniform strategy applies.")

    # Regional Sales Bar
    region_sales = df_filtered.groupby('Region')['Revenue_INR'].sum().reset_index()
    fig_region = px.pie(region_sales, names='Region', values='Revenue_INR', title='Revenue Share by Region', color_discrete_sequence=px.colors.sequential.RdBu)
    st.plotly_chart(fig_region, use_container_width=True)

# --- Tab 4: Customer Insights ---
with tab4:
    col_c, col_d = st.columns(2)
    
    with col_c:
        st.subheader("Channel Performance")
        channel_perf = df_filtered.groupby("Channel")[["Revenue_INR", "Order_ID"]].agg({"Revenue_INR":"sum", "Order_ID":"count"}).reset_index()
        channel_perf['AOV'] = channel_perf['Revenue_INR'] / channel_perf['Order_ID']
        
        fig_channel = px.bar(channel_perf, x="Channel", y="AOV", title="Average Order Value by Channel", color="Channel", color_discrete_map={"Dine-In":"#DA291C", "Takeaway":"#FFC72C", "Delivery":"#27251F"})
        st.plotly_chart(fig_channel, use_container_width=True)

    with col_d:
        st.subheader("Age Group Preferences")
        age_sales = df_filtered.groupby('Age_Group')['Revenue_INR'].sum().reset_index()
        fig_age = px.bar(age_sales, y='Age_Group', x='Revenue_INR', orientation='h', title='Revenue by Age Group', color_discrete_sequence=['#FFC72C'])
        st.plotly_chart(fig_age, use_container_width=True)

# --- Tab 5: Promo Effectiveness ---
with tab5:
    st.subheader("Promotion Impact")
    
    promo_stats = df_filtered.groupby("Promo_Code")["Revenue_INR"].agg(["sum", "mean", "count"]).reset_index()
    promo_stats.columns = ["Promo Code", "Total Revenue", "Avg Revenue", "Usage Count"]
    
    st.dataframe(promo_stats.style.highlight_max(axis=0, color='lightgreen'))
    
    # Impact of Promo vs No Promo
    avg_rev_promo = df_filtered[df_filtered['Is_Promo_Used']==1]['Revenue_INR'].mean()
    avg_rev_no_promo = df_filtered[df_filtered['Is_Promo_Used']==0]['Revenue_INR'].mean()
    
    st.metric(label="Lift in AOV with Promo", value=f"₹{avg_rev_promo:.2f}", delta=f"{avg_rev_promo - avg_rev_no_promo:.2f}")

st.sidebar.markdown("---")
st.sidebar.markdown("Built with ❤️ by Antigravity")

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Page configuration
st.set_page_config(
    page_title="Global Superstore Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        color: #1f77b4;
        margin-bottom: 2rem;
    }
    .kpi-container {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin: 0.5rem 0;
    }
    .kpi-value {
        font-size: 2rem;
        font-weight: bold;
    }
    .kpi-label {
        font-size: 1rem;
        opacity: 0.8;
    }
    .sidebar .sidebar-content {
        background-color: #f0f2f6;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    """Load and prepare the dataset"""
    
    
    try:
        # For demonstration, we'll create a sample dataset similar to Global Superstore
        # In practice, you would load your actual dataset here
        # df = pd.read_csv('Global_Superstore.csv')
        # pd.read_csv('superstore.csv')
        # Creating sample data that mimics Global Superstore structure
        np.random.seed(42)
        n_records = 5000
        
        regions = ['North America', 'Europe', 'Asia Pacific', 'Latin America']
        categories = ['Technology', 'Furniture', 'Office Supplies']
        sub_categories = {
            'Technology': ['Phones', 'Computers', 'Accessories', 'Machines'],
            'Furniture': ['Chairs', 'Tables', 'Bookcases', 'Furnishings'],
            'Office Supplies': ['Paper', 'Binders', 'Storage', 'Art', 'Labels']
        }
        
        segments = ['Consumer', 'Corporate', 'Home Office']
        ship_modes = ['Standard Class', 'Second Class', 'First Class', 'Same Day']
        
        # Generate sample data
        data = []
        for i in range(n_records):
            region = np.random.choice(regions)
            category = np.random.choice(categories)
            sub_category = np.random.choice(sub_categories[category])
            segment = np.random.choice(segments)
            ship_mode = np.random.choice(ship_modes)
            
            # Generate realistic sales and profit values
            base_sales = np.random.exponential(500)
            profit_margin = np.random.normal(0.15, 0.1)
            sales = round(base_sales, 2)
            profit = round(sales * profit_margin, 2)
            
            # Generate order and ship dates
            order_date = pd.Timestamp('2021-01-01') + pd.Timedelta(days=np.random.randint(0, 1095))
            ship_date = order_date + pd.Timedelta(days=np.random.randint(1, 10))
            
            data.append({
                'Order_ID': f'US-{2021}-{i+1000000}',
                'Order_Date': order_date,
                'Ship_Date': ship_date,
                'Ship_Mode': ship_mode,
                'Customer_ID': f'CG-{np.random.randint(10000, 99999)}',
                'Customer_Name': f'Customer_{np.random.randint(1, 1000)}',
                'Segment': segment,
                'Country': region,
                'Region': region,
                'Category': category,
                'Sub_Category': sub_category,
                'Product_Name': f'{sub_category} Product {i}',
                'Sales': sales,
                'Quantity': np.random.randint(1, 10),
                'Discount': round(np.random.uniform(0, 0.5), 2),
                'Profit': profit
            })
        
        df = pd.DataFrame(data)
        return df
    
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return None

def clean_data(df):
    """Clean and prepare the dataset"""
    if df is None:
        return None
    
    # Convert date columns
    df['Order_Date'] = pd.to_datetime(df['Order_Date'])
    df['Ship_Date'] = pd.to_datetime(df['Ship_Date'])
    
    # Create additional useful columns
    df['Year'] = df['Order_Date'].dt.year
    df['Month'] = df['Order_Date'].dt.month
    df['Quarter'] = df['Order_Date'].dt.quarter
    df['Profit_Margin'] = (df['Profit'] / df['Sales'] * 100).round(2)
    
    # Remove any rows with missing critical values
    df = df.dropna(subset=['Sales', 'Profit'])
    
    return df

def create_kpi_metric(title, value, delta=None, delta_color="normal"):
    """Create a styled KPI metric"""
    if isinstance(value, (int, float)):
        if abs(value) >= 1000000:
            display_value = f"${value/1000000:.1f}M"
        elif abs(value) >= 1000:
            display_value = f"${value/1000:.1f}K"
        else:
            display_value = f"${value:.0f}"
    else:
        display_value = str(value)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.metric(
            label=title,
            value=display_value,
            delta=delta,
            delta_color=delta_color
        )

def main():
    # Header
    st.markdown('<h1 class="main-header">📊 Global Superstore Dashboard</h1>', unsafe_allow_html=True)
    
    # Load and clean data
    with st.spinner('Loading data...'):
        df = load_data()
        if df is None:
            st.error("Failed to load data. Please check your dataset.")
            return
        
        df = clean_data(df)
        if df is None:
            st.error("Failed to clean data.")
            return
    
    # Sidebar filters
    st.sidebar.header("🔍 Filters")
    
    # Region filter
    regions = ['All'] + sorted(df['Region'].unique().tolist())
    selected_region = st.sidebar.selectbox("Select Region:", regions)
    
    # Category filter
    categories = ['All'] + sorted(df['Category'].unique().tolist())
    selected_category = st.sidebar.selectbox("Select Category:", categories)
    
    # Sub-Category filter (dynamic based on category selection)
    if selected_category == 'All':
        sub_categories = ['All'] + sorted(df['Sub_Category'].unique().tolist())
    else:
        sub_categories = ['All'] + sorted(df[df['Category'] == selected_category]['Sub_Category'].unique().tolist())
    selected_sub_category = st.sidebar.selectbox("Select Sub-Category:", sub_categories)
    
    # Date range filter
    min_date = df['Order_Date'].min().date()
    max_date = df['Order_Date'].max().date()
    
    date_range = st.sidebar.date_input(
        "Select Date Range:",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )
    
    # Segment filter
    segments = ['All'] + sorted(df['Segment'].unique().tolist())
    selected_segment = st.sidebar.selectbox("Select Segment:", segments)
    
    # Apply filters
    filtered_df = df.copy()
    
    if selected_region != 'All':
        filtered_df = filtered_df[filtered_df['Region'] == selected_region]
    
    if selected_category != 'All':
        filtered_df = filtered_df[filtered_df['Category'] == selected_category]
    
    if selected_sub_category != 'All':
        filtered_df = filtered_df[filtered_df['Sub_Category'] == selected_sub_category]
    
    if selected_segment != 'All':
        filtered_df = filtered_df[filtered_df['Segment'] == selected_segment]
    
    # Apply date filter
    if len(date_range) == 2:
        start_date, end_date = date_range
        filtered_df = filtered_df[
            (filtered_df['Order_Date'].dt.date >= start_date) & 
            (filtered_df['Order_Date'].dt.date <= end_date)
        ]
    
    # Display current filters
    st.sidebar.markdown("---")
    st.sidebar.markdown("**Current Filters:**")
    st.sidebar.markdown(f"• Region: {selected_region}")
    st.sidebar.markdown(f"• Category: {selected_category}")
    st.sidebar.markdown(f"• Sub-Category: {selected_sub_category}")
    st.sidebar.markdown(f"• Segment: {selected_segment}")
    
    # Check if filtered data is empty
    if filtered_df.empty:
        st.warning("No data available for the selected filters. Please adjust your selection.")
        return
    
    # Key Performance Indicators
    st.header("📈 Key Performance Indicators")
    
    # Calculate KPIs
    total_sales = filtered_df['Sales'].sum()
    total_profit = filtered_df['Profit'].sum()
    profit_margin = (total_profit / total_sales * 100) if total_sales > 0 else 0
    total_orders = filtered_df['Order_ID'].nunique()
    avg_order_value = total_sales / total_orders if total_orders > 0 else 0
    
    # Display KPIs in columns
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        create_kpi_metric("Total Sales", total_sales)
    
    with col2:
        create_kpi_metric("Total Profit", total_profit)
    
    with col3:
        create_kpi_metric("Profit Margin", f"{profit_margin:.1f}%")
    
    with col4:
        create_kpi_metric("Total Orders", total_orders)
    
    with col5:
        create_kpi_metric("Avg Order Value", avg_order_value)
    
    st.markdown("---")
    
    # Charts section
    col1, col2 = st.columns(2)
    
    with col1:
        # Sales by Category
        st.subheader("💰 Sales by Category")
        category_sales = filtered_df.groupby('Category')['Sales'].sum().reset_index()
        fig_cat = px.pie(
            category_sales, 
            values='Sales', 
            names='Category',
            title="Sales Distribution by Category",
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        fig_cat.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig_cat, use_container_width=True)
    
    with col2:
        # Profit by Region
        st.subheader("🌍 Profit by Region")
        region_profit = filtered_df.groupby('Region')['Profit'].sum().reset_index()
        fig_region = px.bar(
            region_profit,
            x='Region',
            y='Profit',
            title="Profit by Region",
            color='Profit',
            color_continuous_scale='Viridis'
        )
        fig_region.update_layout(showlegend=False)
        st.plotly_chart(fig_region, use_container_width=True)
    
    # Sales and Profit Trend
    st.subheader("📊 Sales and Profit Trend Over Time")
    
    # Monthly aggregation
    monthly_data = filtered_df.groupby([filtered_df['Order_Date'].dt.to_period('M')]).agg({
        'Sales': 'sum',
        'Profit': 'sum'
    }).reset_index()
    monthly_data['Order_Date'] = monthly_data['Order_Date'].astype(str)
    
    # Create subplot with secondary y-axis
    fig_trend = make_subplots(specs=[[{"secondary_y": True}]])
    
    # Add sales trace
    fig_trend.add_trace(
        go.Scatter(
            x=monthly_data['Order_Date'],
            y=monthly_data['Sales'],
            name="Sales",
            line=dict(color="#1f77b4", width=3)
        ),
        secondary_y=False,
    )
    
    # Add profit trace
    fig_trend.add_trace(
        go.Scatter(
            x=monthly_data['Order_Date'],
            y=monthly_data['Profit'],
            name="Profit",
            line=dict(color="#ff7f0e", width=3)
        ),
        secondary_y=True,
    )
    
    # Update layout
    fig_trend.update_xaxes(title_text="Month")
    fig_trend.update_yaxes(title_text="Sales ($)", secondary_y=False)
    fig_trend.update_yaxes(title_text="Profit ($)", secondary_y=True)
    fig_trend.update_layout(
        title="Monthly Sales and Profit Trend",
        hovermode='x unified',
        height=400
    )
    
    st.plotly_chart(fig_trend, use_container_width=True)
    
    # Two columns for additional charts
    col1, col2 = st.columns(2)
    
    with col1:
        # Top 5 Customers by Sales
        st.subheader("🏆 Top 5 Customers by Sales")
        top_customers = filtered_df.groupby('Customer_Name')['Sales'].sum().sort_values(ascending=False).head(5).reset_index()
        
        fig_customers = px.bar(
            top_customers,
            x='Sales',
            y='Customer_Name',
            orientation='h',
            title="Top 5 Customers by Sales Volume",
            color='Sales',
            color_continuous_scale='Blues'
        )
        fig_customers.update_layout(
            yaxis={'categoryorder': 'total ascending'},
            showlegend=False,
            height=400
        )
        st.plotly_chart(fig_customers, use_container_width=True)
    
    with col2:
        # Segment Performance
        st.subheader("🎯 Segment Performance")
        segment_data = filtered_df.groupby('Segment').agg({
            'Sales': 'sum',
            'Profit': 'sum',
            'Order_ID': 'nunique'
        }).reset_index()
        segment_data.columns = ['Segment', 'Sales', 'Profit', 'Orders']
        segment_data['Profit_Margin'] = (segment_data['Profit'] / segment_data['Sales'] * 100).round(2)
        
        fig_segment = px.scatter(
            segment_data,
            x='Sales',
            y='Profit',
            size='Orders',
            color='Segment',
            title="Segment Performance (Sales vs Profit)",
            hover_data=['Profit_Margin']
        )
        fig_segment.update_layout(height=400)
        st.plotly_chart(fig_segment, use_container_width=True)
    
    # Sub-Category Analysis
    st.subheader("📋 Sub-Category Performance Analysis")
    
    sub_cat_data = filtered_df.groupby('Sub_Category').agg({
        'Sales': 'sum',
        'Profit': 'sum',
        'Quantity': 'sum'
    }).reset_index()
    sub_cat_data['Profit_Margin'] = (sub_cat_data['Profit'] / sub_cat_data['Sales'] * 100).round(2)
    sub_cat_data = sub_cat_data.sort_values('Sales', ascending=False)
    
    # Heatmap for sub-category performance
    fig_heatmap = px.treemap(
        sub_cat_data.head(15),  # Top 15 sub-categories
        path=['Sub_Category'],
        values='Sales',
        color='Profit_Margin',
        title="Sub-Category Performance (Size: Sales, Color: Profit Margin)",
        color_continuous_scale='RdYlGn'
    )
    fig_heatmap.update_layout(height=500)
    st.plotly_chart(fig_heatmap, use_container_width=True)
    
    # Detailed Data Table
    st.subheader("📋 Detailed Performance Table")
    
    # Summary table
    summary_table = filtered_df.groupby(['Region', 'Category', 'Sub_Category']).agg({
        'Sales': 'sum',
        'Profit': 'sum',
        'Quantity': 'sum',
        'Order_ID': 'nunique'
    }).reset_index()
    summary_table.columns = ['Region', 'Category', 'Sub_Category', 'Sales', 'Profit', 'Quantity', 'Orders']
    summary_table['Profit_Margin'] = (summary_table['Profit'] / summary_table['Sales'] * 100).round(2)
    summary_table = summary_table.sort_values('Sales', ascending=False)
    
    # Format currency columns
    summary_table['Sales'] = summary_table['Sales'].apply(lambda x: f"${x:,.2f}")
    summary_table['Profit'] = summary_table['Profit'].apply(lambda x: f"${x:,.2f}")
    summary_table['Profit_Margin'] = summary_table['Profit_Margin'].apply(lambda x: f"{x:.1f}%")
    
    st.dataframe(
        summary_table,
        use_container_width=True,
        height=400
    )
    
    # Additional Insights
    st.markdown("---")
    st.header("💡 Key Insights")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🎯 Performance Highlights")
        
        # Best performing category
        best_category = filtered_df.groupby('Category')['Profit'].sum().idxmax()
        best_category_profit = filtered_df.groupby('Category')['Profit'].sum().max()
        
        # Most profitable region
        best_region = filtered_df.groupby('Region')['Profit'].sum().idxmax()
        best_region_profit = filtered_df.groupby('Region')['Profit'].sum().max()
        
        # Highest margin sub-category
        sub_cat_margins = filtered_df.groupby('Sub_Category').agg({
            'Sales': 'sum',
            'Profit': 'sum'
        })
        sub_cat_margins['Margin'] = (sub_cat_margins['Profit'] / sub_cat_margins['Sales'] * 100)
        best_margin_subcat = sub_cat_margins['Margin'].idxmax()
        best_margin_value = sub_cat_margins['Margin'].max()
        
        st.success(f"🏆 **Best Category by Profit:** {best_category} (${best_category_profit:,.0f})")
        st.info(f"🌟 **Most Profitable Region:** {best_region} (${best_region_profit:,.0f})")
        st.success(f"💎 **Highest Margin Sub-Category:** {best_margin_subcat} ({best_margin_value:.1f}%)")
    
    with col2:
        st.subheader("⚠️ Areas for Improvement")
        
        # Lowest performing category
        worst_category = filtered_df.groupby('Category')['Profit'].sum().idxmin()
        worst_category_profit = filtered_df.groupby('Category')['Profit'].sum().min()
        
        # Lowest margin sub-category
        worst_margin_subcat = sub_cat_margins['Margin'].idxmin()
        worst_margin_value = sub_cat_margins['Margin'].min()
        
        # Loss-making products
        loss_products = filtered_df[filtered_df['Profit'] < 0]['Sub_Category'].value_counts().head(1)
        
        st.warning(f"📉 **Lowest Profit Category:** {worst_category} (${worst_category_profit:,.0f})")
        st.warning(f"⚡ **Lowest Margin Sub-Category:** {worst_margin_subcat} ({worst_margin_value:.1f}%)")
        
        if not loss_products.empty:
            st.error(f"🔴 **Most Loss-Making Sub-Category:** {loss_products.index[0]} ({loss_products.iloc[0]} loss orders)")
    
    # Footer with data info
    st.markdown("---")
    st.markdown(f"""
    **Dashboard Summary:**
    - Total Records Analyzed: {len(filtered_df):,}
    - Date Range: {filtered_df['Order_Date'].min().strftime('%Y-%m-%d')} to {filtered_df['Order_Date'].max().strftime('%Y-%m-%d')}
    - Last Updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
    """)

if __name__ == "__main__":
    main()
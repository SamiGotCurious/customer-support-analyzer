import streamlit as st
import pandas as pd
from data_processing import load_data, detect_columns, process_data, filter_data
from visualizations import plot_tickets_trend, plot_resolution_time_trend, plot_csat_vs_resolution, plot_sla_breach_pie
from insights import generate_insights
import io

# Page config
st.set_page_config(page_title="Support Analytics", page_icon="📊", layout="wide")

# Custom CSS for modern styling
st.markdown("""
<style>
    .metric-card {
        background-color: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 20px;
        box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.1);
        text-align: center;
    }
    .metric-value {
        font-size: 2rem;
        font-weight: 700;
        color: #0f172a;
    }
    .metric-label {
        font-size: 0.875rem;
        font-weight: 500;
        color: #64748b;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .stApp {
        background-color: #ffffff;
    }
</style>
""", unsafe_allow_html=True)

st.title("📊 Customer Support Analytics Tool")
st.markdown("Upload a CSV or Excel file containing your support ticket data to generate instant insights.")

# File Upload Section
uploaded_file = st.file_uploader("Upload Support Data (CSV or Excel)", type=['csv', 'xlsx', 'xls'])

if uploaded_file is not None:
    with st.spinner('Processing data...'):
        df, err = load_data(uploaded_file)
        
    if err:
        st.error(f"Error loading file: {err}")
    else:
        st.success(f"Successfully loaded {len(df)} rows.")
        
        # Detect Columns
        col_mapping = detect_columns(df)
        
        st.sidebar.header("Settings & Filters")
        
        # Column Mapping Verification
        with st.sidebar.expander("Column Mapping", expanded=False):
            st.write("Automatically detected columns:")
            for k, v in col_mapping.items():
                selected = st.selectbox(f"{k.replace('_', ' ').title()}", 
                             options=['None'] + list(df.columns), 
                             index=list(df.columns).index(v) + 1 if v in df.columns else 0)
                col_mapping[k] = selected if selected != 'None' else None
                
        # SLA Setting
        sla_hours = st.sidebar.number_input("SLA Threshold (Hours)", min_value=1, value=48)
        
        # Process Data
        df_processed = process_data(df, col_mapping, sla_hours)
        
        # Filters
        st.sidebar.subheader("Filters")
        
        # Date Filter
        cre_col = col_mapping['created_time']
        if cre_col and pd.api.types.is_datetime64_any_dtype(df_processed[cre_col]):
            min_date = df_processed[cre_col].min().date()
            max_date = df_processed[cre_col].max().date()
            if not pd.isna(min_date) and not pd.isna(max_date):
                date_range = st.sidebar.date_input("Date Range", [min_date, max_date], min_value=min_date, max_value=max_date)
                if len(date_range) == 2:
                    start_date, end_date = date_range
                else:
                    start_date, end_date = min_date, max_date
            else:
                start_date, end_date = None, None
        else:
            start_date, end_date = None, None
            
        # Issue Type Filter
        iss_col = col_mapping['issue_type']
        selected_issues = []
        if iss_col:
            issue_types = df_processed[iss_col].dropna().unique().tolist()
            selected_issues = st.sidebar.multiselect("Issue Types", options=issue_types, default=issue_types)
            
        # Apply Filters
        if start_date and end_date:
            df_filtered = filter_data(df_processed, col_mapping, start_date, end_date, selected_issues)
        else:
            df_filtered = df_processed
            
        if df_filtered.empty:
            st.warning("No data matches the selected filters.")
        else:
            # Metrics Calculation
            total_tickets = len(df_filtered)
            resolved_tickets = df_filtered[col_mapping['resolved_time']].notna().sum() if col_mapping['resolved_time'] else 0
            
            avg_res_time = "N/A"
            if 'resolution_time_hrs' in df_filtered.columns:
                val = df_filtered['resolution_time_hrs'].mean()
                if not pd.isna(val):
                    avg_res_time = f"{val:.1f} hrs"
                    
            sla_breach_pct = "N/A"
            if 'sla_breached' in df_filtered.columns:
                val = df_filtered['sla_breached'].mean() * 100
                if not pd.isna(val):
                    sla_breach_pct = f"{val:.1f}%"
                    
            avg_csat = "N/A"
            csat_col = col_mapping['csat']
            if csat_col and csat_col in df_filtered.columns:
                val = df_filtered[csat_col].mean()
                if not pd.isna(val):
                    avg_csat = f"{val:.2f}"
            
            # Overview Metrics
            st.markdown("### Overview Metrics")
            m1, m2, m3, m4 = st.columns(4)
            
            with m1:
                st.markdown(f'<div class="metric-card"><div class="metric-value">{total_tickets}</div><div class="metric-label">Tickets Created</div></div>', unsafe_allow_html=True)
            with m2:
                st.markdown(f'<div class="metric-card"><div class="metric-value">{avg_res_time}</div><div class="metric-label">Avg Resolution</div></div>', unsafe_allow_html=True)
            with m3:
                st.markdown(f'<div class="metric-card"><div class="metric-value">{sla_breach_pct}</div><div class="metric-label">SLA Breach Rate</div></div>', unsafe_allow_html=True)
            with m4:
                st.markdown(f'<div class="metric-card"><div class="metric-value">{avg_csat}</div><div class="metric-label">Avg CSAT</div></div>', unsafe_allow_html=True)
                
            st.markdown("<br>", unsafe_allow_html=True)
            
            # Tabs for layout
            tab1, tab2, tab3 = st.tabs(["📈 Trends & Visuals", "💡 Auto-Insights", "💾 Export Data"])
            
            with tab1:
                col1, col2 = st.columns(2)
                with col1:
                    fig_trend = plot_tickets_trend(df_filtered, col_mapping)
                    if fig_trend: st.plotly_chart(fig_trend, use_container_width=True)
                    else: st.info("Not enough dates to plot ticket trend.")
                    
                    fig_csat = plot_csat_vs_resolution(df_filtered, col_mapping)
                    if fig_csat: st.plotly_chart(fig_csat, use_container_width=True)
                    
                with col2:
                    fig_res = plot_resolution_time_trend(df_filtered, col_mapping)
                    if fig_res: st.plotly_chart(fig_res, use_container_width=True)
                    else: st.info("Not enough resolved tickets to plot resolution trend.")
                    
                    fig_sla = plot_sla_breach_pie(df_filtered)
                    if fig_sla: st.plotly_chart(fig_sla, use_container_width=True)
                    
            with tab2:
                st.markdown("### AI-Generated Insights")
                insights_list = generate_insights(df_filtered, col_mapping)
                for ins in insights_list:
                    st.info(ins)
                    
            with tab3:
                st.markdown("### Export Processed Data & Insights")
                
                # CSV Export
                csv = df_filtered.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="Download Processed Data as CSV",
                    data=csv,
                    file_name='processed_support_data.csv',
                    mime='text/csv',
                )
                
                # Insights Text Export
                insights_text = "Customer Support Analytics - Insights\n\n"
                insights_text += "\n".join([f"- {i.replace('*', '')}" for i in insights_list])
                st.download_button(
                    label="Download Insights Report",
                    data=insights_text.encode('utf-8'),
                    file_name='support_insights.txt',
                    mime='text/plain',
                )
else:
    st.info("Awaiting file upload. Please upload a CSV or XLSX file to begin.")

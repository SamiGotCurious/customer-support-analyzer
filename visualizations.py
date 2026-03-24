import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

def style_fig(fig):
    fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(family="Inter, Roboto, sans-serif"),
        margin=dict(l=20, r=20, t=40, b=20)
    )
    return fig

def plot_tickets_trend(df, col_mapping):
    cre_col = col_mapping['created_time']
    res_col = col_mapping['resolved_time']
    
    if not cre_col:
        return None
        
    df_trend = pd.DataFrame()
    if cre_col in df.columns:
        created = df[cre_col].dt.date.value_counts().reset_index()
        created.columns = ['Date', 'Created']
        df_trend = created
        
    if res_col and res_col in df.columns:
        resolved = df[res_col].dt.date.value_counts().reset_index()
        resolved.columns = ['Date', 'Resolved']
        if not df_trend.empty:
            df_trend = pd.merge(df_trend, resolved, on='Date', how='outer')
        else:
            df_trend = resolved
            
    if df_trend.empty:
        return None
        
    df_trend = df_trend.fillna(0).sort_values('Date')
    
    fig = go.Figure()
    if 'Created' in df_trend.columns:
        fig.add_trace(go.Scatter(x=df_trend['Date'], y=df_trend['Created'], mode='lines+markers', name='Created', line=dict(color='#3b82f6', width=3)))
    if 'Resolved' in df_trend.columns:
        fig.add_trace(go.Scatter(x=df_trend['Date'], y=df_trend['Resolved'], mode='lines+markers', name='Resolved', line=dict(color='#10b981', width=3)))
        
    fig.update_layout(title="Daily Tickets Created vs Resolved", hovermode="x unified")
    return style_fig(fig)

def plot_resolution_time_trend(df, col_mapping):
    res_col = col_mapping['resolved_time']
    if not res_col or 'resolution_time_hrs' not in df.columns:
        return None
        
    trend = df.dropna(subset=[res_col, 'resolution_time_hrs']).copy()
    if trend.empty:
        return None
        
    trend['Date'] = trend[res_col].dt.date
    daily_avg = trend.groupby('Date')['resolution_time_hrs'].mean().reset_index()
    
    fig = px.bar(daily_avg, x='Date', y='resolution_time_hrs', title="Average Resolution Time (Hours) over Time")
    fig.update_traces(marker_color='#8b5cf6', opacity=0.8)
    return style_fig(fig)

def plot_csat_vs_resolution(df, col_mapping):
    csat_col = col_mapping['csat']
    if not csat_col or 'resolution_time_hrs' not in df.columns:
        return None
        
    scatter_df = df.dropna(subset=[csat_col, 'resolution_time_hrs'])
    if scatter_df.empty:
        return None
        
    fig = px.scatter(scatter_df, x='resolution_time_hrs', y=csat_col, 
                     title="Resolution Time vs CSAT",
                     opacity=0.6,
                     color_discrete_sequence=['#f43f5e'])
    
    fig.update_traces(marker=dict(size=8, line=dict(width=1, color='DarkSlateGrey')))
    return style_fig(fig)

def plot_sla_breach_pie(df):
    if 'sla_breached' not in df.columns:
        return None
        
    breach_counts = df['sla_breached'].value_counts().reset_index()
    breach_counts.columns = ['Status', 'Count']
    breach_counts['Status'] = breach_counts['Status'].map({True: 'Breached', False: 'Met SLA'})
    
    fig = px.pie(breach_counts, names='Status', values='Count', title="SLA Compliance",
                 color='Status', color_discrete_map={'Breached': '#ef4444', 'Met SLA': '#10b981'},
                 hole=0.4)
    return style_fig(fig)

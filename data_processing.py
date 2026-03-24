import pandas as pd
import numpy as np

def load_data(uploaded_file):
    try:
        if uploaded_file.name.endswith('.csv'):
            df = pd.read_csv(uploaded_file)
        elif uploaded_file.name.endswith(('.xls', '.xlsx')):
            df = pd.read_excel(uploaded_file)
        else:
            return None, "Unsupported file format"
        return df, None
    except Exception as e:
        return None, str(e)

def detect_columns(df):
    col_mapping = {
        'created_time': None,
        'resolved_time': None,
        'csat': None,
        'ticket_id': None,
        'issue_type': None
    }
    
    cols = [c.lower() for c in df.columns]
    
    for c in sorted(df.columns, key=len):
        lc = c.lower()
        if col_mapping['created_time'] is None and any(x in lc for x in ['created', 'start', 'opened', 'date']):
            if 'resolve' not in lc and 'close' not in lc and 'end' not in lc:
                col_mapping['created_time'] = c
        if col_mapping['resolved_time'] is None and any(x in lc for x in ['resolve', 'close', 'end']):
            col_mapping['resolved_time'] = c
        if col_mapping['csat'] is None and any(x in lc for x in ['csat', 'satisfaction', 'rating', 'score']):
            col_mapping['csat'] = c
        if col_mapping['ticket_id'] is None and any(x in lc for x in ['ticket', 'id', 'case']):
            col_mapping['ticket_id'] = c
        if col_mapping['issue_type'] is None and any(x in lc for x in ['type', 'category', 'topic', 'tag', 'issue']):
            col_mapping['issue_type'] = c
            
    return col_mapping

def process_data(df, col_mapping, sla_hours=48):
    df_clean = df.copy()
    
    cre_col = col_mapping['created_time']
    res_col = col_mapping['resolved_time']
    csat_col = col_mapping['csat']
    
    if cre_col:
        df_clean[cre_col] = pd.to_datetime(df_clean[cre_col], errors='coerce')
    if res_col:
        df_clean[res_col] = pd.to_datetime(df_clean[res_col], errors='coerce')
    if csat_col:
        df_clean[csat_col] = pd.to_numeric(df_clean[csat_col], errors='coerce')
        
    df_clean['resolution_time_hrs'] = np.nan
    df_clean['sla_breached'] = False
    
    if cre_col and res_col:
        duration = df_clean[res_col] - df_clean[cre_col]
        df_clean['resolution_time_hrs'] = duration.dt.total_seconds() / 3600.0
        df_clean['sla_breached'] = df_clean['resolution_time_hrs'] > sla_hours
        
    return df_clean

def filter_data(df, col_mapping, start_date, end_date, issue_types):
    cre_col = col_mapping['created_time']
    iss_col = col_mapping['issue_type']
    
    filtered_df = df.copy()
    
    if cre_col and not filtered_df.empty:
        # Convert datetime column to date for comparison
        dates = filtered_df[cre_col].dt.date
        mask = (dates >= start_date) & (dates <= end_date)
        filtered_df = filtered_df[mask]
        
    if iss_col and issue_types and not filtered_df.empty:
        filtered_df = filtered_df[filtered_df[iss_col].isin(issue_types)]
        
    return filtered_df

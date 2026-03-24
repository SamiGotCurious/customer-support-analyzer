def generate_insights(df, col_mapping):
    insights = []
    
    if df.empty:
        return ["Not enough data to generate insights."]
        
    csat_col = col_mapping['csat']
    has_res = 'resolution_time_hrs' in df.columns
    has_csat = csat_col and csat_col in df.columns
    
    # SLA Insight
    if 'sla_breached' in df.columns:
        breach_rate = df['sla_breached'].mean() * 100
        if breach_rate > 20:
            insights.append("⚠️ **High SLA Breach Rate**: Over 20% of tickets are breaching SLA. Consider reviewing staffing levels or bottlenecks in common issue types.")
        elif breach_rate < 5:
            insights.append("✅ **Excellent SLA Adherence**: Less than 5% of tickets are breaching SLA. Outstanding performance!")
            
    # CSAT vs Resolution Insight
    if has_res and has_csat:
        valid_df = df.dropna(subset=['resolution_time_hrs', csat_col])
        if len(valid_df) > 5:
            corr = valid_df['resolution_time_hrs'].corr(valid_df[csat_col])
            if corr < -0.3:
                insights.append("📉 **CSAT Correlation**: Higher resolution times clearly correlate with lower CSAT scores. Prioritizing speed could significantly boost customer satisfaction.")
            elif corr > 0.3:
                insights.append("🤔 **Unusual CSAT Trend**: Higher resolution times correlate with higher CSAT scores. Perhaps complex issues are being resolved thoroughly.")
            else:
                insights.append("⚖️ **CSAT Independent of Speed**: Resolution time does not strongly correlate with CSAT. Quality of response might be the primary driver of satisfaction.")
                
    # Volume vs Resolution Insight
    cre_col = col_mapping['created_time']
    if cre_col and has_res:
        trend = df.copy()
        trend['Date'] = trend[cre_col].dt.date
        daily = trend.groupby('Date').agg(volume=(cre_col, 'count'), avg_res=('resolution_time_hrs', 'mean')).dropna()
        if len(daily) > 5:
            vol_corr = daily['volume'].corr(daily['avg_res'])
            if vol_corr > 0.5:
                insights.append("📊 **Volume Impact**: Spikes in ticket volume strongly impact resolution times. You may need dynamic capacity management.")
            elif vol_corr < 0.2:
                insights.append("🛡️ **Resilient Operations**: Spikes in volume do not proportionally impact resolution time, indicating a resilient operational structure.")
                
    if not insights:
        insights.append("Not enough overlapping data points to confidently generate specific insights.")
        
    return insights

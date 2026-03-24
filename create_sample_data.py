import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def generate_sample_data(num_records=500):
    np.random.seed(42)
    end_date = datetime.now()
    start_date = end_date - timedelta(days=30)
    
    # Generate Created Times
    created_times = [start_date + timedelta(days=np.random.randint(0, 30), hours=np.random.randint(0, 24)) for _ in range(num_records)]
    
    # Determine Resolution Times
    hours_to_resolve = np.random.exponential(scale=36, size=num_records)
    resolved_times = [c + timedelta(hours=float(h)) for c, h in zip(created_times, hours_to_resolve)]
    
    # CSAT mostly based on resolution time
    csats = []
    for h in hours_to_resolve:
        base_csat = np.random.normal(4.5, 0.5) if h < 24 else np.random.normal(3.5, 0.8)
        if h > 48:
            base_csat = np.random.normal(2.5, 1.0)
        base_csat = max(1.0, min(5.0, base_csat))
        csats.append(round(base_csat))
        
    issue_types = np.random.choice(
        ['Billing', 'Technical Issue', 'Account Access', 'Feature Request', 'Other'], 
        size=num_records, 
        p=[0.2, 0.4, 0.2, 0.1, 0.1]
    )
    ticket_ids = [f"TKT-{1000+i}" for i in range(num_records)]
    
    df = pd.DataFrame({
        'Ticket ID': ticket_ids,
        'Created Time': created_times,
        'Resolved Time': resolved_times,
        'Issue Type': issue_types,
        'CSAT Score': csats
    })
    
    # Introduce ~5% missing CSAT
    df.loc[df.sample(frac=0.05).index, 'CSAT Score'] = np.nan
    
    # Sort chronologically
    df.sort_values('Created Time', inplace=True)
    df.to_csv('sample_support_data.csv', index=False)
    print("Sample data generated successfully as sample_support_data.csv!")

if __name__ == "__main__":
    generate_sample_data()

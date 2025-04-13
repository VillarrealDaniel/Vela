import numpy as np
import pandas as pd
import datetime

def get_stress_level(biometric_data):
    """
    Calculate stress level based on biometric data
    
    Args:
        biometric_data (dict): Dictionary containing biometric data from OURA Ring
        
    Returns:
        int: Stress level on a scale of 1-10, where 10 is most stressed
    """
    # Default values in case certain metrics are missing
    heart_rate = biometric_data.get('heart_rate', 70)
    hrv = biometric_data.get('hrv', 50)
    respiratory_rate = biometric_data.get('respiratory_rate', 16)
    sleep_score = biometric_data.get('sleep_score', 75)
    
    # Define normal ranges
    # These ranges could be personalized for each user in a more advanced implementation
    NORMAL_HR_RANGE = (60, 80)  # Normal resting heart rate range
    NORMAL_HRV_RANGE = (40, 70)  # Normal HRV range
    NORMAL_RESP_RANGE = (12, 20)  # Normal respiratory rate range
    
    # Calculate stress factors for each metric
    
    # Heart rate stress factor (higher heart rate = higher stress)
    if heart_rate < NORMAL_HR_RANGE[0]:
        hr_stress = 3  # Below normal might indicate relaxation
    elif heart_rate <= NORMAL_HR_RANGE[1]:
        hr_stress = 5  # Normal range
    else:
        # Scale stress level based on how much heart rate exceeds normal range
        hr_excess = (heart_rate - NORMAL_HR_RANGE[1]) / 20  # Normalize
        hr_stress = 5 + min(5, 5 * hr_excess)  # Max 10
    
    # HRV stress factor (lower HRV = higher stress)
    if hrv > NORMAL_HRV_RANGE[1]:
        hrv_stress = 3  # Above normal indicates relaxation
    elif hrv >= NORMAL_HRV_RANGE[0]:
        hrv_stress = 5  # Normal range
    else:
        # Scale stress level based on how much HRV is below normal range
        hrv_deficit = (NORMAL_HRV_RANGE[0] - hrv) / 20  # Normalize
        hrv_stress = 5 + min(5, 5 * hrv_deficit)  # Max 10
    
    # Respiratory rate stress factor (higher rate = higher stress)
    if respiratory_rate < NORMAL_RESP_RANGE[0]:
        resp_stress = 3  # Below normal might indicate relaxation
    elif respiratory_rate <= NORMAL_RESP_RANGE[1]:
        resp_stress = 5  # Normal range
    else:
        # Scale stress level based on how much respiratory rate exceeds normal range
        resp_excess = (respiratory_rate - NORMAL_RESP_RANGE[1]) / 5  # Normalize
        resp_stress = 5 + min(5, 5 * resp_excess)  # Max 10
    
    # Sleep influence (lower sleep score = higher baseline stress)
    if sleep_score >= 90:
        sleep_factor = 0.8  # Excellent sleep reduces overall stress
    elif sleep_score >= 75:
        sleep_factor = 1.0  # Normal sleep, neutral impact
    elif sleep_score >= 60:
        sleep_factor = 1.2  # Poor sleep increases stress
    else:
        sleep_factor = 1.4  # Very poor sleep significantly increases stress
    
    # Calculate weighted average of stress factors
    # Heart rate and HRV are more significant indicators
    weighted_stress = (0.4 * hr_stress + 0.4 * hrv_stress + 0.2 * resp_stress) * sleep_factor
    
    # Round to nearest integer and ensure it's within 1-10 range
    stress_level = round(max(1, min(10, weighted_stress)))
    
    return stress_level

def detect_stress(biometric_data, threshold=7):
    """
    Detect if current biometric data indicates stress
    
    Args:
        biometric_data (dict): Dictionary containing biometric data
        threshold (int): Stress level threshold to consider as stressed
        
    Returns:
        bool: True if stressed, False otherwise
    """
    stress_level = get_stress_level(biometric_data)
    return stress_level >= threshold

def analyze_stress_patterns(stress_history):
    """
    Analyze stress patterns from historical stress data
    
    Args:
        stress_history (list): List of dictionaries containing stress history
        
    Returns:
        dict: Dictionary containing stress pattern analysis
    """
    if not stress_history or len(stress_history) < 5:
        return {
            "average_stress": 0,
            "max_stress": 0,
            "min_stress": 0,
            "stress_variability": 0,
            "high_stress_periods": [],
            "typical_recovery_time": 0
        }
    
    # Convert to DataFrame for easier analysis
    df = pd.DataFrame(stress_history)
    
    # Convert timestamps to datetime objects if they're strings
    if df['timestamp'].dtype == 'object':
        df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    # Sort by timestamp
    df = df.sort_values('timestamp')
    
    # Calculate basic statistics
    avg_stress = df['stress_level'].mean()
    max_stress = df['stress_level'].max()
    min_stress = df['stress_level'].min()
    stress_variability = df['stress_level'].std()
    
    # Identify high stress periods (consecutive readings above threshold)
    high_stress_threshold = 7
    df['is_high_stress'] = df['stress_level'] >= high_stress_threshold
    
    # Find periods of consecutive high stress
    high_stress_periods = []
    current_period = None
    
    for i, row in df.iterrows():
        if row['is_high_stress']:
            if current_period is None:
                current_period = {
                    'start': row['timestamp'],
                    'peak_stress': row['stress_level'],
                    'end': row['timestamp']
                }
            else:
                current_period['end'] = row['timestamp']
                current_period['peak_stress'] = max(current_period['peak_stress'], row['stress_level'])
        else:
            if current_period is not None:
                # Only include periods that last at least 5 minutes
                duration = (current_period['end'] - current_period['start']).total_seconds() / 60
                if duration >= 5:
                    current_period['duration_minutes'] = duration
                    high_stress_periods.append(current_period)
                current_period = None
    
    # Add final period if it exists
    if current_period is not None:
        duration = (current_period['end'] - current_period['start']).total_seconds() / 60
        if duration >= 5:
            current_period['duration_minutes'] = duration
            high_stress_periods.append(current_period)
    
    # Calculate typical recovery time (from high to normal stress)
    recovery_times = []
    
    for i in range(len(df) - 1):
        if df.iloc[i]['is_high_stress'] and not df.iloc[i+1]['is_high_stress']:
            # Found a transition from high to normal stress
            recovery_start = df.iloc[i]['timestamp']
            
            # Find the next high stress point
            for j in range(i+1, len(df)):
                if df.iloc[j]['is_high_stress']:
                    recovery_end = df.iloc[j]['timestamp']
                    recovery_time = (recovery_end - recovery_start).total_seconds() / 60
                    recovery_times.append(recovery_time)
                    break
    
    # Calculate average recovery time
    typical_recovery_time = 0
    if recovery_times:
        typical_recovery_time = sum(recovery_times) / len(recovery_times)
    
    # Format high stress periods for output
    formatted_periods = []
    for period in high_stress_periods:
        formatted_periods.append({
            'start': period['start'].strftime('%Y-%m-%d %H:%M:%S'),
            'end': period['end'].strftime('%Y-%m-%d %H:%M:%S'),
            'duration_minutes': period['duration_minutes'],
            'peak_stress': period['peak_stress']
        })
    
    # Return analysis results
    return {
        "average_stress": round(avg_stress, 1),
        "max_stress": max_stress,
        "min_stress": min_stress,
        "stress_variability": round(stress_variability, 1),
        "high_stress_periods": formatted_periods,
        "typical_recovery_time": round(typical_recovery_time, 1)
    }

def get_stress_triggers(stress_history, journal_entries):
    """
    Identify potential stress triggers based on stress history and journal entries
    
    Args:
        stress_history (list): List of dictionaries containing stress history
        journal_entries (list): List of dictionaries containing journal entries
        
    Returns:
        list: List of potential stress triggers with frequency
    """
    if not stress_history or not journal_entries:
        return []
    
    # Convert journal entries to DataFrame
    df_journal = pd.DataFrame(journal_entries)
    
    # Convert timestamps to datetime objects if they're strings
    if df_journal['timestamp'].dtype == 'object':
        df_journal['timestamp'] = pd.to_datetime(df_journal['timestamp'])
    
    # Create DataFrame for stress history
    df_stress = pd.DataFrame(stress_history)
    if df_stress['timestamp'].dtype == 'object':
        df_stress['timestamp'] = pd.to_datetime(df_stress['timestamp'])
    
    # Sort by timestamp
    df_journal = df_journal.sort_values('timestamp')
    df_stress = df_stress.sort_values('timestamp')
    
    # Identify high stress periods
    high_stress_threshold = 7
    df_stress['is_high_stress'] = df_stress['stress_level'] >= high_stress_threshold
    
    # Find journal entries that occurred around high stress periods
    potential_triggers = {}
    
    for i, stress_row in df_stress[df_stress['is_high_stress']].iterrows():
        stress_time = stress_row['timestamp']
        
        # Look for journal entries within 2 hours before the high stress reading
        window_start = stress_time - pd.Timedelta(hours=2)
        window_end = stress_time
        
        nearby_entries = df_journal[(df_journal['timestamp'] >= window_start) & 
                                    (df_journal['timestamp'] <= window_end)]
        
        # Extract keywords from nearby entries
        for _, entry in nearby_entries.iterrows():
            if 'stressors' in entry and entry['stressors']:
                stressors = entry['stressors'].split(',')
                for stressor in stressors:
                    stressor = stressor.strip().lower()
                    if stressor:
                        if stressor in potential_triggers:
                            potential_triggers[stressor] += 1
                        else:
                            potential_triggers[stressor] = 1
    
    # Convert to list of dictionaries and sort by frequency
    triggers_list = [{"trigger": k, "frequency": v} for k, v in potential_triggers.items()]
    triggers_list.sort(key=lambda x: x["frequency"], reverse=True)
    
    return triggers_list[:10]  # Return top 10 triggers

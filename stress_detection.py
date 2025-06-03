import numpy as np
import pandas as pd
import datetime

def get_stress_level(biometric_data, baseline=None, historical_data=None):
    """
    Calculate stress level based on biometric data
    
    Args:
        biometric_data (dict): Dictionary containing biometric data from OURA Ring
        baseline (float, optional): Baseline stress level calculated from historical data
        historical_data (pd.DataFrame, optional): Historical biometric data for personalized calculation
        
    Returns:
        float: Stress level on a scale of 1-10, where 10 is most stressed
    """
    import streamlit as st
    
    # Default values in case certain metrics are missing
    heart_rate = biometric_data.get('heart_rate', 70)
    hrv = biometric_data.get('hrv', 50)
    respiratory_rate = biometric_data.get('respiratory_rate', 16)
    sleep_score = biometric_data.get('sleep_score', 75)
    temperature = biometric_data.get('temperature', 36.5)
    
    # Define normal ranges that will be personalized if historical data exists
    NORMAL_HR_RANGE = (60, 80)  # Default normal resting heart rate range
    NORMAL_HRV_RANGE = (40, 70)  # Default normal HRV range
    NORMAL_RESP_RANGE = (12, 20)  # Default normal respiratory rate range
    NORMAL_TEMP_RANGE = (36.1, 37.1)  # Default normal temperature range
    
    # Personalize normal ranges if historical data is available
    if historical_data is not None and not historical_data.empty:
        try:
            # For heart rate
            if 'avg_heart_rate' in historical_data.columns:
                avg_hr = historical_data['avg_heart_rate'].mean()
                if not pd.isna(avg_hr) and avg_hr > 0:
                    # Set personalized range based on user's average
                    NORMAL_HR_RANGE = (avg_hr * 0.9, avg_hr * 1.1)
                    print(f"Using personalized HR range: {NORMAL_HR_RANGE}")
            
            # For HRV
            if 'avg_hrv' in historical_data.columns:
                avg_hrv = historical_data['avg_hrv'].mean()
                if not pd.isna(avg_hrv) and avg_hrv > 0:
                    # Set personalized range based on user's average
                    NORMAL_HRV_RANGE = (avg_hrv * 0.8, avg_hrv * 1.2)
                    print(f"Using personalized HRV range: {NORMAL_HRV_RANGE}")
            
            # For respiratory rate
            if 'respiratory_rate' in historical_data.columns:
                avg_resp = historical_data['respiratory_rate'].mean()
                if not pd.isna(avg_resp) and avg_resp > 0:
                    # Set personalized range based on user's average
                    NORMAL_RESP_RANGE = (avg_resp * 0.9, avg_resp * 1.1)
                    print(f"Using personalized respiratory range: {NORMAL_RESP_RANGE}")
            
            # For temperature
            if 'avg_temperature' in historical_data.columns:
                avg_temp = historical_data['avg_temperature'].mean()
                if not pd.isna(avg_temp) and avg_temp > 35:  # Basic validation
                    # Set personalized range based on user's average
                    NORMAL_TEMP_RANGE = (avg_temp - 0.3, avg_temp + 0.3)
                    print(f"Using personalized temperature range: {NORMAL_TEMP_RANGE}")
                    
        except Exception as e:
            print(f"Error personalizing normal ranges: {str(e)}")
    
    # Calculate stress factors for each metric
    
    # Heart rate stress factor (higher heart rate = higher stress)
    if heart_rate < NORMAL_HR_RANGE[0]:
        hr_stress = 3  # Below normal might indicate relaxation
    elif heart_rate <= NORMAL_HR_RANGE[1]:
        hr_stress = 5  # Normal range
    else:
        # Scale stress level based on how much heart rate exceeds normal range
        hr_excess = (heart_rate - NORMAL_HR_RANGE[1]) / (NORMAL_HR_RANGE[1] * 0.25)  # Normalize by 25% of upper range
        hr_stress = 5 + min(5, 5 * hr_excess)  # Max 10
    
    # HRV stress factor (lower HRV = higher stress)
    if hrv > NORMAL_HRV_RANGE[1]:
        hrv_stress = 3  # Above normal indicates relaxation
    elif hrv >= NORMAL_HRV_RANGE[0]:
        hrv_stress = 5  # Normal range
    else:
        # Scale stress level based on how much HRV is below normal range
        hrv_deficit = (NORMAL_HRV_RANGE[0] - hrv) / (NORMAL_HRV_RANGE[0] * 0.5)  # Normalize by 50% of lower range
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
    
    # Temperature stress factor (higher temperature often indicates stress/illness)
    temp_stress = 5  # Default neutral value
    if temperature > NORMAL_TEMP_RANGE[1]:
        # Higher temperature could indicate stress or illness
        temp_excess = (temperature - NORMAL_TEMP_RANGE[1]) / 0.5  # Normalize by 0.5°C
        temp_stress = 5 + min(5, 5 * temp_excess)  # Max 10
    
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
    stress_factors = [hr_stress, hrv_stress, resp_stress]
    weights = [0.4, 0.4, 0.2]  # Heart rate and HRV are more significant indicators
    
    # Add temperature if it's elevated
    if temperature > NORMAL_TEMP_RANGE[1]:
        stress_factors.append(temp_stress)
        # Recalculate weights to include temperature
        weights = [0.35, 0.35, 0.15, 0.15]
    
    # Calculate the main stress score
    weighted_stress = sum(f * w for f, w in zip(stress_factors, weights)) * sleep_factor
    
    # Incorporate baseline if available
    if baseline is not None and isinstance(baseline, (int, float)) and baseline > 0:
        try:
            # Use the baseline to smooth the calculation (60% current, 40% baseline)
            weighted_stress = (0.6 * weighted_stress) + (0.4 * baseline)
            print(f"Incorporating stress baseline of {baseline:.1f}")
        except Exception as e:
            print(f"Error incorporating baseline: {str(e)}")
    
    # If historical data includes time-of-day patterns, incorporate them
    if historical_data is not None and not historical_data.empty:
        try:
            current_hour = datetime.datetime.now().hour
            
            # Check if we have time-of-day columns
            has_time_patterns = any(col in historical_data.columns for col in 
                                    ['morning_avg_hr', 'afternoon_avg_hr', 'evening_avg_hr'])
            
            if has_time_patterns:
                # Determine current time of day
                if 5 <= current_hour < 12:  # Morning
                    time_of_day = 'morning'
                elif 12 <= current_hour < 18:  # Afternoon
                    time_of_day = 'afternoon'
                elif 18 <= current_hour < 22:  # Evening
                    time_of_day = 'evening'
                else:  # Night
                    time_of_day = 'night'
                
                # If we have data for this time of day, adjust the stress level
                tod_hr_col = f"{time_of_day}_avg_hr"
                tod_hrv_col = f"{time_of_day}_avg_hrv"
                
                # Check if current HR is significantly different from typical HR for this time of day
                if tod_hr_col in historical_data.columns and not historical_data[tod_hr_col].isna().all():
                    avg_tod_hr = historical_data[tod_hr_col].mean()
                    if not pd.isna(avg_tod_hr) and avg_tod_hr > 0:
                        hr_deviation = (heart_rate - avg_tod_hr) / avg_tod_hr
                        
                        # If HR is higher than usual for this time, increase stress estimate
                        if hr_deviation > 0.1:  # More than 10% higher
                            tod_adjustment = min(1.0, hr_deviation)  # Cap at +1 point
                            weighted_stress += tod_adjustment
                            print(f"HR higher than usual for {time_of_day}: +{tod_adjustment:.1f} stress")
                        elif hr_deviation < -0.1:  # More than 10% lower
                            tod_adjustment = max(-0.8, hr_deviation)  # Cap at -0.8 points
                            weighted_stress += tod_adjustment
                            print(f"HR lower than usual for {time_of_day}: {tod_adjustment:.1f} stress")
                
                # Do the same for HRV
                if tod_hrv_col in historical_data.columns and not historical_data[tod_hrv_col].isna().all():
                    avg_tod_hrv = historical_data[tod_hrv_col].mean()
                    if not pd.isna(avg_tod_hrv) and avg_tod_hrv > 0:
                        hrv_deviation = (avg_tod_hrv - hrv) / avg_tod_hrv  # Inverted because lower HRV = more stress
                        
                        # If HRV is lower than usual for this time, increase stress estimate
                        if hrv_deviation > 0.1:  # More than 10% lower
                            tod_adjustment = min(1.0, hrv_deviation)  # Cap at +1 point
                            weighted_stress += tod_adjustment
                            print(f"HRV lower than usual for {time_of_day}: +{tod_adjustment:.1f} stress")
                        elif hrv_deviation < -0.1:  # More than 10% higher
                            tod_adjustment = max(-0.8, hrv_deviation)  # Cap at -0.8 points
                            weighted_stress += tod_adjustment
                            print(f"HRV higher than usual for {time_of_day}: {tod_adjustment:.1f} stress")
        except Exception as e:
            print(f"Error applying time-of-day patterns: {str(e)}")
    
    # Round to 1 decimal place and ensure it's within 1-10 range
    stress_level = round(max(1, min(10, weighted_stress)), 1)
    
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
    
    # Debug: Print stress level statistics
    print(f"Stress level stats: min={df['stress_level'].min():.1f}, max={df['stress_level'].max():.1f}, mean={df['stress_level'].mean():.1f}")
    high_stress_count = df['is_high_stress'].sum()
    print(f"Found {high_stress_count} readings above threshold {high_stress_threshold}")
    
    # Find periods of consecutive high stress
    high_stress_periods = []
    current_period = None
    
    # Maximum duration for a single stress episode (in minutes)
    MAX_EPISODE_DURATION = 60  # 1 hour max for a single episode
    
    for i, row in df.iterrows():
        if row['is_high_stress']:
            if current_period is None:
                current_period = {
                    'start': row['timestamp'],
                    'peak_stress': row['stress_level'],
                    'end': row['timestamp']
                }
            else:
                # Calculate the time gap between current reading and last end time
                time_gap = (row['timestamp'] - current_period['end']).total_seconds() / 60
                
                # Check if we should start a new episode based on time gap or max duration
                current_duration = (row['timestamp'] - current_period['start']).total_seconds() / 60
                
                if time_gap > 30 or current_duration >= MAX_EPISODE_DURATION:
                    # Save the current episode and start a new one if duration meets minimum
                    duration = (current_period['end'] - current_period['start']).total_seconds() / 60
                    if duration >= 5:
                        current_period['duration_minutes'] = duration
                        high_stress_periods.append(current_period)
                    
                    # Start a new episode
                    current_period = {
                        'start': row['timestamp'],
                        'peak_stress': row['stress_level'],
                        'end': row['timestamp']
                    }
                else:
                    # Continue the current episode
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
    
    # Debug: Print high stress periods found
    print(f"Detected {len(high_stress_periods)} high stress periods lasting >= 5 minutes")
    for i, period in enumerate(high_stress_periods):
        print(f"Period {i+1}: {period['duration_minutes']:.1f} minutes, peak stress: {period['peak_stress']:.1f}")
    
    # Calculate typical recovery time (from high to normal stress)
    recovery_times = []
    
    for i in range(len(df) - 1):
        if df.iloc[i]['is_high_stress'] and not df.iloc[i+1]['is_high_stress']:
            # Found a transition from high to normal stress
            recovery_start = df.iloc[i]['timestamp']
            recovery_end = df.iloc[i+1]['timestamp']
            
            # Calculate recovery time as the duration of this single transition
            recovery_time = (recovery_end - recovery_start).total_seconds() / 60
            
            # Only include reasonable recovery times (ignore gaps > 24 hours)
            if recovery_time <= 1440:  # 24 hours max
                recovery_times.append(recovery_time)
    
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
        
        # Look for journal entries within a bidirectional window around high stress readings
        # 2 hours before and 4 hours after the high stress reading
        window_start = stress_time - pd.Timedelta(hours=2)
        window_end = stress_time + pd.Timedelta(hours=4)
        
        nearby_entries = df_journal[(df_journal['timestamp'] >= window_start) & 
                                    (df_journal['timestamp'] <= window_end)]
                                    
        # Also look for end-of-day journal entries on the same day as the stress reading
        # Teachers often reflect on their whole day in the evening
        stress_day_start = pd.Timestamp(stress_time.date())
        stress_day_end = stress_day_start + pd.Timedelta(days=1) - pd.Timedelta(seconds=1)
        
        # Specifically target evening entries (after 3pm)
        try:
            # Convert timestamps to pandas datetime for consistent comparison
            stress_date = pd.Timestamp(stress_time.date())
            
            # Convert date component to comparable format
            evening_entries = df_journal[
                (df_journal['timestamp'].dt.floor('D') == stress_date) & 
                (df_journal['timestamp'].dt.hour >= 15)
            ]
        except Exception as e:
            print(f"Error finding evening entries: {e}")
            evening_entries = pd.DataFrame(columns=df_journal.columns)
        
        # Combine both nearby and evening entries, removing duplicates
        relevant_entries = pd.concat([nearby_entries, evening_entries]).drop_duplicates()
        
        # Extract keywords from all relevant entries
        for _, entry in relevant_entries.iterrows():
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

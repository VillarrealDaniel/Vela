import requests
import json
import datetime
import time
import os
import pandas as pd

class OuraAPI:
    """
    Class to handle interactions with the OURA Ring API
    """
    def __init__(self, token):
        self.token = token
        self.base_url = "https://api.ouraring.com/v2"
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }
    
    def test_connection(self):
        """
        Test the connection to the OURA API
        
        Returns:
            bool: True if connection is successful, False otherwise
        """
        try:
            # Try to get user info to test the connection
            response = requests.get(
                f"{self.base_url}/usercollection/personal_info", 
                headers=self.headers
            )
            return response.status_code == 200
        except Exception as e:
            print(f"Error testing connection: {e}")
            return False
    
    def get_latest_data(self):
        """
        Get the latest available data from OURA Ring
        
        Returns:
            dict: Dictionary containing the latest biometric data
        """
        try:
            # Get today's date
            today = datetime.date.today()
            yesterday = today - datetime.timedelta(days=1)
            
            # Format dates for API requests
            start_date = yesterday.strftime("%Y-%m-%d")
            end_date = today.strftime("%Y-%m-%d")
            
            # Get heart rate data
            heart_rate_response = requests.get(
                f"{self.base_url}/usercollection/heartrate",
                headers=self.headers,
                params={
                    "start_date": start_date,
                    "end_date": end_date
                }
            )
            
            # Get HRV data
            hrv_response = requests.get(
                f"{self.base_url}/usercollection/hrv",
                headers=self.headers,
                params={
                    "start_date": start_date,
                    "end_date": end_date
                }
            )
            
            # Get sleep data
            sleep_response = requests.get(
                f"{self.base_url}/usercollection/sleep",
                headers=self.headers,
                params={
                    "start_date": start_date,
                    "end_date": end_date
                }
            )
            
            # Get daily activity
            activity_response = requests.get(
                f"{self.base_url}/usercollection/daily_activity",
                headers=self.headers,
                params={
                    "start_date": start_date,
                    "end_date": end_date
                }
            )
            
            # Check if all responses are successful
            if (heart_rate_response.status_code == 200 and 
                hrv_response.status_code == 200 and
                sleep_response.status_code == 200 and
                activity_response.status_code == 200):
                
                # Parse JSON responses
                heart_rate_data = heart_rate_response.json()
                hrv_data = hrv_response.json()
                sleep_data = sleep_response.json()
                activity_data = activity_response.json()
                
                # Extract the latest values
                latest_data = {}
                
                # Get the latest heart rate
                if heart_rate_data.get("data") and len(heart_rate_data["data"]) > 0:
                    # Sort by timestamp and get the latest reading
                    sorted_hr = sorted(heart_rate_data["data"], key=lambda x: x.get("timestamp", ""), reverse=True)
                    if sorted_hr and len(sorted_hr) > 0:
                        latest_data["heart_rate"] = sorted_hr[0].get("bpm", 0)
                
                # Get the latest HRV
                if hrv_data.get("data") and len(hrv_data["data"]) > 0:
                    # Sort by timestamp and get the latest reading
                    sorted_hrv = sorted(hrv_data["data"], key=lambda x: x.get("timestamp", ""), reverse=True)
                    if sorted_hrv and len(sorted_hrv) > 0:
                        latest_data["hrv"] = sorted_hrv[0].get("rmssd", 0)
                
                # Get sleep data
                if sleep_data.get("data") and len(sleep_data["data"]) > 0:
                    latest_sleep = sleep_data["data"][-1]
                    latest_data["sleep_score"] = latest_sleep.get("score", 0)
                    latest_data["sleep_duration"] = latest_sleep.get("duration", 0)
                    latest_data["deep_sleep"] = latest_sleep.get("deep_sleep_duration", 0)
                    latest_data["respiratory_rate"] = latest_sleep.get("average_breathing", 0)
                
                # Get activity data
                if activity_data.get("data") and len(activity_data["data"]) > 0:
                    latest_activity = activity_data["data"][-1]
                    latest_data["steps"] = latest_activity.get("steps", 0)
                    latest_data["activity_score"] = latest_activity.get("score", 0)
                    latest_data["calories"] = latest_activity.get("calories", 0)
                
                # Add timestamp
                latest_data["timestamp"] = datetime.datetime.now().isoformat()
                
                return latest_data
            else:
                # Print error if any request failed
                print(f"Error getting data. Heart rate: {heart_rate_response.status_code}, HRV: {hrv_response.status_code}, Sleep: {sleep_response.status_code}, Activity: {activity_response.status_code}")
                return None
                
        except Exception as e:
            print(f"Error getting latest data: {e}")
            return None
    
    def get_historical_data(self, days=30):
        """
        Get historical data for the specified number of days
        
        Args:
            days (int): Number of days to fetch data for
            
        Returns:
            dict: Dictionary containing historical data
        """
        try:
            # Calculate date range
            end_date = datetime.date.today()
            start_date = end_date - datetime.timedelta(days=days)
            
            # Format dates for API requests
            start_date_str = start_date.strftime("%Y-%m-%d")
            end_date_str = end_date.strftime("%Y-%m-%d")
            
            # Get heart rate data
            heart_rate_response = requests.get(
                f"{self.base_url}/usercollection/heartrate",
                headers=self.headers,
                params={
                    "start_date": start_date_str,
                    "end_date": end_date_str
                }
            )
            
            # Get HRV data
            hrv_response = requests.get(
                f"{self.base_url}/usercollection/hrv",
                headers=self.headers,
                params={
                    "start_date": start_date_str,
                    "end_date": end_date_str
                }
            )
            
            # Get sleep data
            sleep_response = requests.get(
                f"{self.base_url}/usercollection/sleep",
                headers=self.headers,
                params={
                    "start_date": start_date_str,
                    "end_date": end_date_str
                }
            )
            
            # Get daily activity
            activity_response = requests.get(
                f"{self.base_url}/usercollection/daily_activity",
                headers=self.headers,
                params={
                    "start_date": start_date_str,
                    "end_date": end_date_str
                }
            )
            
            # Check if all responses are successful
            if (heart_rate_response.status_code == 200 and 
                hrv_response.status_code == 200 and
                sleep_response.status_code == 200 and
                activity_response.status_code == 200):
                
                # Parse JSON responses
                heart_rate_data = heart_rate_response.json()
                hrv_data = hrv_response.json()
                sleep_data = sleep_response.json()
                activity_data = activity_response.json()
                
                # Create dictionary for historical data
                historical_data = {
                    "heart_rate": heart_rate_data.get("data", []),
                    "hrv": hrv_data.get("data", []),
                    "sleep": sleep_data.get("data", []),
                    "activity": activity_data.get("data", [])
                }
                
                return historical_data
            else:
                # Print error if any request failed
                print(f"Error getting historical data. Heart rate: {heart_rate_response.status_code}, HRV: {hrv_response.status_code}, Sleep: {sleep_response.status_code}, Activity: {activity_response.status_code}")
                return None
                
        except Exception as e:
            print(f"Error getting historical data: {e}")
            return None

    def get_daily_summaries(self, days=30):
        """
        Get daily summaries for the specified number of days
        
        Args:
            days (int): Number of days to fetch summaries for
            
        Returns:
            pandas.DataFrame: DataFrame containing daily summaries
        """
        try:
            # Get historical data
            historical_data = self.get_historical_data(days)
            
            if historical_data:
                # Prepare data for daily summaries
                daily_summaries = []
                
                # Process sleep data
                for sleep in historical_data["sleep"]:
                    day = sleep.get("day", "")
                    if not day:
                        continue
                    
                    summary = {
                        "date": day,
                        "sleep_score": sleep.get("score", 0),
                        "sleep_duration": sleep.get("duration", 0) / 3600,  # Convert to hours
                        "deep_sleep": sleep.get("deep_sleep_duration", 0) / 3600,  # Convert to hours
                        "respiratory_rate": sleep.get("average_breathing", 0)
                    }
                    
                    # Find matching activity data
                    for activity in historical_data["activity"]:
                        if activity.get("day", "") == day:
                            summary["steps"] = activity.get("steps", 0)
                            summary["activity_score"] = activity.get("score", 0)
                            summary["calories"] = activity.get("calories", 0)
                            break
                    
                    # Calculate average heart rate and HRV for the day
                    day_heart_rates = [hr.get("bpm", 0) for hr in historical_data["heart_rate"] 
                                     if hr.get("timestamp", "").startswith(day)]
                    
                    day_hrvs = [hrv.get("rmssd", 0) for hrv in historical_data["hrv"] 
                              if hrv.get("timestamp", "").startswith(day)]
                    
                    if day_heart_rates:
                        summary["avg_heart_rate"] = sum(day_heart_rates) / len(day_heart_rates)
                    else:
                        summary["avg_heart_rate"] = 0
                    
                    if day_hrvs:
                        summary["avg_hrv"] = sum(day_hrvs) / len(day_hrvs)
                    else:
                        summary["avg_hrv"] = 0
                    
                    daily_summaries.append(summary)
                
                # Convert to DataFrame
                df_summaries = pd.DataFrame(daily_summaries)
                
                # Sort by date
                if not df_summaries.empty:
                    df_summaries.sort_values("date", inplace=True)
                
                return df_summaries
            else:
                return pd.DataFrame()
                
        except Exception as e:
            print(f"Error getting daily summaries: {e}")
            return pd.DataFrame()

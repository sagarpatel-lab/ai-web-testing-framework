#!/usr/bin/env python3
"""
Fetch "My Tasks" data directly from the API
"""
import requests

def fetch_my_tasks():
    api_url = "https://opsapi.workpulse.com/api/PeopleLite/myTasks"
    headers = {
        "Authorization": "Bearer <YOUR_ACCESS_TOKEN>",  # Replace with the actual token if required
        "Content-Type": "application/json",
    }

    print("Fetching 'My Tasks' data from API...")
    response = requests.post(api_url, headers=headers)

    if response.status_code == 200:
        print("\n[SUCCESS] Data fetched successfully:")
        print(response.json())
    else:
        print(f"\n[ERROR] Failed to fetch data. Status code: {response.status_code}")
        print(response.text)

if __name__ == "__main__":
    fetch_my_tasks()

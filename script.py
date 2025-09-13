import os
import json
import requests
from requests.auth import HTTPBasicAuth

def create_servicenow_incident():
    # Configuration
    url = 'https://dev328165.service-now.com/api/now/table/incident'
    
    # Headers
    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json"
    }
    
    # Payload
    payload = {
        'short_description': "This is for python 19/08/2025",
        'description': "Incident created via Python API",
        'urgency': '3',  # Low urgency
        'impact': '3',   # Low impact
        'category': 'Software'
    }
    
    # Get credentials from environment variables
    username = os.getenv('SERVICENOW_USERNAME', 'admin')  # fallback for demo
    password = os.getenv('SERVICENOW_PASSWORD', '3Efu2Art$SL*')  # fallback for demo
    
    try:
        # Make the API request
        response = requests.post(
            url, 
            auth=HTTPBasicAuth(username, password),
            headers=headers, 
            data=json.dumps(payload),
            timeout=30
        )
        
        # Check if request was successful
        if response.status_code == 201:
            result = response.json()
            incident_number = result['result']['number']
            sys_id = result['result']['sys_id']
            print(f"✅ Incident created successfully!")
            print(f"Incident Number: {incident_number}")
            print(f"System ID: {sys_id}")
            return result
        else:
            print(f" Failed to create incident. Status Code: {response.status_code}")
            print(f"Response: {response.text}")
            return None
            
    except requests.exceptions.ConnectionError:
        print(" Connection error. Check your network or ServiceNow instance URL.")
        return None
    except requests.exceptions.Timeout:
        print(" Request timeout. ServiceNow instance may be slow.")
        return None
    except requests.exceptions.RequestException as e:
        print(f" Request failed: {str(e)}")
        return None
    except json.JSONDecodeError:
        print(" Invalid JSON response from ServiceNow")
        return None

if __name__ == "__main__":
   
    
    create_servicenow_incident()
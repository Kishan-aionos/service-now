import os
import json
import requests
from requests.auth import HTTPBasicAuth

class IncidentStatusChecker:
    def __init__(self):
        self.base_url = 'https://dev328165.service-now.com/api/now/table/incident'
        self.headers = {
            "Accept": "application/json",
            "Content-Type": "application/json"
        }
        self.username = os.getenv('SERVICENOW_USERNAME', 'admin')
        self.password = os.getenv('SERVICENOW_PASSWORD', '3Efu2Art$SL*')
        
        # Status mappings
        self.status_map = {
            '1': 'New',
            '2': 'In Progress', 
            '3': 'On Hold',
            '6': 'Resolved',
            '7': 'Closed',
            '8': 'Canceled'
        }

    def check_incident_status(self, incident_id):
        """
        Check if incident is resolved by incident number or sys_id
        Returns: dict with status info or None if error
        """
        try:
            # First try to get by incident number (e.g., INC0000123)
            if incident_id.upper().startswith('INC'):
                url = f"{self.base_url}?sysparm_query=number={incident_id}"
            else:
                # Assume it's a sys_id
                url = f"{self.base_url}/{incident_id}"
            
            response = requests.get(
                url,
                auth=HTTPBasicAuth(self.username, self.password),
                headers=self.headers,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                
                # Handle different response formats
                if 'result' in result:
                    if isinstance(result['result'], list):
                        if result['result']:
                            incident = result['result'][0]
                        else:
                            return None
                    else:
                        incident = result['result']
                else:
                    return None
                
                return self._process_incident_status(incident)
                
            else:
                print(f"❌ Error: Unable to retrieve incident. Status Code: {response.status_code}")
                return None
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Network Error: {str(e)}")
            return None
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            return None

    def _process_incident_status(self, incident):
        """Process incident data and return status information"""
        if not incident:
            return None
            
        state = incident.get('state', '')
        status_name = self.status_map.get(state, f"Unknown ({state})")
        
        # Determine if resolved
        is_resolved = state in ['6', '7']  # Resolved or Closed
        is_closed = state == '7'
        
        status_info = {
            'incident_number': incident.get('number', 'N/A'),
            'sys_id': incident.get('sys_id', 'N/A'),
            'status_code': state,
            'status_name': status_name,
            'is_resolved': is_resolved,
            'is_closed': is_closed,
            'short_description': incident.get('short_description', 'N/A'),
            'assigned_to': self._get_assigned_to(incident),
            'created_on': incident.get('sys_created_on', 'N/A'),
            'updated_on': incident.get('sys_updated_on', 'N/A'),
            'resolution_notes': incident.get('close_notes', 'N/A')
        }
        
        return status_info

    def _get_assigned_to(self, incident):
        """Extract assigned user information"""
        assigned_to = incident.get('assigned_to', '')
        if isinstance(assigned_to, dict):
            return assigned_to.get('display_value', 'Unassigned')
        return assigned_to if assigned_to else 'Unassigned'

    def display_status(self, incident_id):
        """Display incident status in a user-friendly format"""
        print(f"\n🔍 Checking status for incident: {incident_id}")
        print("-" * 60)
        
        status_info = self.check_incident_status(incident_id)
        
        if not status_info:
            print("❌ Incident not found or unable to retrieve information.")
            return False
        
        # Display basic info
        print(f"📋 Incident Number: {status_info['incident_number']}")
        print(f"📝 Description: {status_info['short_description']}")
        print(f"👤 Assigned to: {status_info['assigned_to']}")
        print(f"📅 Created: {status_info['created_on']}")
        print(f"🔄 Last Updated: {status_info['updated_on']}")
        
        # Status with visual indicators
        status = status_info['status_name']
        if status_info['is_resolved']:
            if status_info['is_closed']:
                print(f"✅ Status: {status} - INCIDENT IS FULLY RESOLVED AND CLOSED")
            else:
                print(f"✅ Status: {status} - INCIDENT IS RESOLVED")
            
            if status_info['resolution_notes'] != 'N/A':
                print(f"📋 Resolution Notes: {status_info['resolution_notes']}")
        else:
            if status_info['status_name'] == 'New':
                print(f"🆕 Status: {status} - INCIDENT IS NOT YET RESOLVED")
            elif status_info['status_name'] == 'In Progress':
                print(f"🔄 Status: {status} - INCIDENT IS BEING WORKED ON")
            elif status_info['status_name'] == 'On Hold':
                print(f"⏸️ Status: {status} - INCIDENT IS ON HOLD")
            else:
                print(f"❓ Status: {status} - INCIDENT IS NOT RESOLVED")
        
        print("-" * 60)
        return status_info

    def is_resolved(self, incident_id):
        """Simple method to check if incident is resolved (returns True/False)"""
        status_info = self.check_incident_status(incident_id)
        return status_info['is_resolved'] if status_info else False

    def quick_status_check(self, incident_id):
        """Quick status check - returns just the essential info"""
        status_info = self.check_incident_status(incident_id)
        
        if not status_info:
            return f"❌ Incident {incident_id} not found"
        
        resolved_text = "✅ RESOLVED" if status_info['is_resolved'] else "❌ NOT RESOLVED"
        return f"Incident {status_info['incident_number']}: {status_info['status_name']} - {resolved_text}"


def main():
    """Main function for interactive usage"""
    checker = IncidentStatusChecker()
    
    print("🎫 ServiceNow Incident Status Checker")
    print("="*50)
    
    while True:
        print("\nOptions:")
        print("1. Check detailed incident status")
        print("2. Quick resolution check")
        print("3. Check multiple incidents")
        print("0. Exit")
        
        choice = input("\nEnter your choice: ").strip()
        
        if choice == '1':
            incident_id = input("Enter incident ID (number like INC0000123 or sys_id): ").strip()
            if incident_id:
                checker.display_status(incident_id)
            else:
                print("❌ Please enter a valid incident ID.")
        
        elif choice == '2':
            incident_id = input("Enter incident ID: ").strip()
            if incident_id:
                result = checker.quick_status_check(incident_id)
                print(f"\n{result}")
            else:
                print("❌ Please enter a valid incident ID.")
        
        elif choice == '3':
            incidents_input = input("Enter incident IDs separated by commas: ").strip()
            if incidents_input:
                incident_ids = [id.strip() for id in incidents_input.split(',')]
                print(f"\n📊 Checking {len(incident_ids)} incidents:")
                print("-" * 60)
                
                for incident_id in incident_ids:
                    result = checker.quick_status_check(incident_id)
                    print(result)
            else:
                print("❌ Please enter valid incident IDs.")
        
        elif choice == '0':
            print("👋 Goodbye!")
            break
        
        else:
            print("❌ Invalid choice. Please try again.")


# Example usage functions
def check_single_incident(incident_id):
    """Function to check a single incident - can be imported and used"""
    checker = IncidentStatusChecker()
    return checker.display_status(incident_id)

def is_incident_resolved(incident_id):
    """Simple function to check if incident is resolved - returns True/False"""
    checker = IncidentStatusChecker()
    return checker.is_resolved(incident_id)


if __name__ == "__main__":
    # Set environment variables:
    # export SERVICENOW_USERNAME="your_username"
    # export SERVICENOW_PASSWORD="your_password"
    
    # You can run interactively:
    main()
    
    # Or use directly:
    # check_single_incident("INC0000123")
    # print(is_incident_resolved("INC0000123"))
import os
import requests
from dotenv import load_dotenv
from utils import fetch_entity_data, write_to_csv, write_combined_csv

# Load environment variables from .env file
load_dotenv()

CLIENT_ID = os.getenv("PROCURIFY_CLIENT_ID")
CLIENT_SECRET = os.getenv("PROCURIFY_CLIENT_SECRET")

def get_access_token():
    """
    Obtain an OAuth2 access token using client credentials grant.
    """
    url = "https://cottonwoodk12.procurify.com/oauth/token"
    headers = {"Content-Type": "application/json"}
    data = {
        "grant_type": "client_credentials",
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "audience": "https://api.procurify.com/"
    }

    try:
        response = requests.post(url, headers=headers, json=data)
        response.raise_for_status()
        token = response.json().get("access_token")
        if token:
            print("✅ Access token retrieved successfully.")
            return token
        else:
            print("❌ Token not found in the JSON response.")
    except requests.exceptions.RequestException as e:
        print(f"❌ Request error while retrieving token: {e}")
    except Exception as e:
        print(f"❌ Unexpected error while retrieving token: {e}")
    
    return None

if __name__ == "__main__":
    # Check for missing credentials
    if not CLIENT_ID or not CLIENT_SECRET:
        print("❌ CLIENT_ID or CLIENT_SECRET is missing in the .env file.")
        exit(1)

    # Retrieve token
    token = get_access_token()
    if token:
        # Define target endpoints to extract
        entities = [
            "users",
            "locations",
            "departments",
            "accounts",
            "vendors",
            "order-items"
        ]
        
        all_data = {}

        for entity in entities:
            print(f"📡 Fetching data from {entity} endpoint...")
            data = fetch_entity_data(token, entity)
            write_to_csv(entity, data)
            all_data[entity] = data

        # Write combined data to single CSV
        write_combined_csv(all_data)

        # Print total row count
        try:
            with open("data/procurify_data.csv", "r", encoding="utf-8") as f:
                row_count = sum(1 for _ in f) - 1  # exclude header
                print(f"📊 Total number of rows: {row_count}")
        except Exception as e:
            print(f"❌ Failed to read row count: {e}")

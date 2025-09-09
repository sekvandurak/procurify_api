import requests
import csv
import os
import json
import time
from collections.abc import Mapping

# Base URL for Procurify API v3
BASE_URL_V3 = "https://cottonwoodk12.procurify.com/api/v3/"

def flatten_dict(d, parent_key='', sep='.'):
    """
    Recursively flattens nested dictionaries using dot notation.
    Example: {'a': {'b': 1}} -> {'a.b': 1}
    """
    items = []
    for k, v in d.items():
        new_key = f"{parent_key}{sep}{k}" if parent_key else k
        if isinstance(v, Mapping):
            items.extend(flatten_dict(v, new_key, sep=sep).items())
        else:
            items.append((new_key, v))
    return dict(items)

def serialize_complex_fields(item):
    """
    Convert list and dict fields into readable JSON strings.
    Useful for writing to CSV.
    """
    for k, v in item.items():
        if isinstance(v, (list, dict)):
            item[k] = json.dumps(v, ensure_ascii=False)
    return item

def fetch_entity_data(token, entity):
    """
    Fetch paginated data from a given Procurify entity endpoint.
    Handles rate limiting and JSON parsing errors.
    """
    headers = {
        "Authorization": f"Bearer {token}",
        "X-Procurify-Client": "api"
    }

    url = f"{BASE_URL_V3}{entity}/"
    results = []

    while url:
        try:
            response = requests.get(url, headers=headers)
        except requests.exceptions.RequestException as e:
            print(f"❌ Connection error while fetching {entity}: {e}")
            break

        if response.status_code == 429:
            # Rate limit exceeded — wait before retrying
            retry_after = int(response.headers.get("Retry-After", "5"))
            print(f"⏳ Rate limit hit. Retrying in {retry_after} seconds...")
            time.sleep(retry_after)
            continue

        if response.status_code != 200:
            print(f"❌ Failed to fetch {entity}. Status: {response.status_code}")
            print(response.text[:500])
            break

        try:
            data = response.json()
        except Exception as e:
            print(f"❌ Failed to parse JSON for {entity}: {e}")
            break

        items = data.get("results") or data.get("data") or data
        if isinstance(items, dict):
            items = [items]

        results.extend(items)
        url = data.get("next") if isinstance(data, dict) else None

    return results

def write_to_csv(entity, data):
    """
    Write individual entity data to its own CSV file.
    """
    if not data:
        print(f"⚠️ No data found for {entity}.")
        return

    flat_data = [serialize_complex_fields(flatten_dict(item)) for item in data]
    all_keys = sorted(set().union(*(d.keys() for d in flat_data)))

    os.makedirs("data", exist_ok=True)
    filepath = os.path.join("data", f"{entity}.csv")

    try:
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=all_keys)
            writer.writeheader()
            writer.writerows(flat_data)
        print(f"✅ {entity}.csv file saved successfully: {filepath}")
    except Exception as e:
        print(f"❌ Failed to write {entity}.csv: {e}")

def write_combined_csv(all_data_dict):
    """
    Combine all entity data into a single CSV file: procurify_data.csv
    """
    if not all_data_dict:
        print("⚠️ No data to combine.")
        return

    combined_rows = []
    for entity, data in all_data_dict.items():
        for row in data:
            row["_entity"] = entity  # Tag each row with its source entity
            row = serialize_complex_fields(flatten_dict(row))
            combined_rows.append(row)

    keys = sorted(set().union(*(r.keys() for r in combined_rows)))

    os.makedirs("data", exist_ok=True)
    filepath = "data/procurify_data.csv"

    try:
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            writer.writerows(combined_rows)
        print(f"📦 Combined CSV file saved: {filepath}")
    except Exception as e:
        print(f"❌ Failed to write procurify_data.csv: {e}")

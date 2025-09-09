# Procurify API Data Extraction

This script authenticates with the Procurify API, retrieves read-only data from multiple endpoints, and exports the results to CSV files.

## ✅ What It Does

- Authenticates using OAuth2 `client_credentials`
- Fetches data from:
  - `users`
  - `locations`
  - `departments`
  - `accounts`
  - `vendors`
  - `order-items`
- Handles pagination and rate-limiting
- Flattens nested JSON fields
- Exports:
  - Individual CSVs per entity in `data/` folder
  - Combined CSV: `data/procurify_data.csv`
  - Prints total row count

## 🚀 How to Run

1. Install dependencies:
   ```bash
   pip install -r requirements.txt

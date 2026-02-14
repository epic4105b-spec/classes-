# Deploying the McDonald's Dashboard

Deploying your Streamlit app to the web is free and easy with Streamlit Community Cloud.

## Deployment Steps

1.  **Create a GitHub Repository**:
    - Go to [GitHub](https://github.com/new) and create a new public repository (e.g., `mcdonalds-analytics`).
    - Upload the following files to the repo:
        - `app.py`
        - `analytics_engine.py`
        - `requirements.txt`
        - `mcd_store_sales_raw.csv` (Optional: if you want the default dataset)

2.  **Sign Up for Streamlit Cloud**:
    - Go to [share.streamlit.io](https://share.streamlit.io/).
    - Sign in with your GitHub account.

3.  **Deploy Your App**:
    - Click **"New app"**.
    - Select your GitHub repository (`mcdonalds-analytics`).
    - Set the **Main file path** to `app.py`.
    - Click **"Deploy!"**.

### Why Streamlit Cloud?
- **Free**: Perfect for demos and portfolio projects.
- **Fast**: Deploys in minutes directly from GitHub.
- **Secure**: Handles HTTPS automatically.

## Running Locally
If you want to run it on another machine:
1.  Install dependencies: `pip install -r requirements.txt`
2.  Run the app: `streamlit run app.py`

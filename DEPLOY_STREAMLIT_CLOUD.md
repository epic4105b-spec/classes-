# Deploying to Streamlit Cloud (No Git Commands)

While Streamlit Community Cloud **requires** a GitHub account, you **DO NOT** need to use git commands. You can do everything from your browser.

## Step 1: Create a GitHub Repository (Web Only)
1.  Go to [github.com/new](https://github.com/new) and sign in.
2.  **Repository name**: `mcdonalds-dashboard`.
3.  **Public**: Ensure it is Public.
4.  Check **"Add a README file"**.
5.  Click **Create repository**.

## Step 2: Upload Files (Drag & Drop)
1.  In your new repository, click **Add file** -> **Upload files**.
2.  Drag and drop these files from your computer:
    - `app.py`
    - `analytics_engine.py`
    - `requirements.txt`
    - `mcd_store_sales_raw.csv`
3.  Scroll down to "Commit changes" and click the green **Commit changes** button.

## Step 3: Deploy on Streamlit Cloud
1.  Go to [share.streamlit.io](https://share.streamlit.io/).
2.  Click **New app**.
3.  Select your GitHub repository (`mcdonalds-dashboard`).
4.  **Main file path**: `app.py` auto-fills.
5.  Click **Deploy!**.

Your app is now live on Streamlit Cloud! 🎈

# Deploying WITHOUT GitHub (Drag & Drop)

If you don't want to use GitHub or the command line, the easiest way to deploy your app for free is **Hugging Face Spaces**.

## Step 1: Create a Hugging Face Account
1.  Go to [huggingface.co/join](https://huggingface.co/join) and sign up (it's free).

## Step 2: Create a New Space
1.  Click your profile picture (top right) -> **New Space**.
2.  **Space name**: `mcdonalds-analytics` (or any name).
3.  **License**: `Apache-2.0` (or any).
4.  **Select the Space SDK**: **Streamlit**.
5.  Click **Create Space**.

## Step 3: Upload Your Files (Drag & Drop)
1.  You will see a page saying "App is running...". Scroll down to the **Files** tab.
2.  Click **+ Add file** -> **Upload files**.
3.  Drag and drop these 4 files from your computer folder:
    - `app.py`
    - `analytics_engine.py`
    - `requirements.txt`
    - `mcd_store_sales_raw.csv` (Important: upload this so the app has data!)
4.  In the "Commit message" box, type "Initial deploy".
5.  Click **Commit changes to main**.

## Step 4: Done!
- The Space will say **Building**.
- In 1-2 minutes, it will switch to **Running**, and your dashboard will be live on the web! 🚀

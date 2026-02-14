import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)

# Constants
NUM_ROWS = 5000
START_DATE = datetime(2023, 1, 1)
END_DATE = datetime(2023, 12, 31)

# McDonald's Menu Items & Prices (INR)
MENU_ITEMS = {
    "Big Mac": {"Category": "Burger", "Price": 220},
    "McChicken": {"Category": "Burger", "Price": 140},
    "McAloo Tikki": {"Category": "Burger", "Price": 60},
    "Filet-O-Fish": {"Category": "Burger", "Price": 170},
    "McSpicy Paneer": {"Category": "Burger", "Price": 180},
    "French Fries (M)": {"Category": "Sides", "Price": 110},
    "Chicken McNuggets (6pc)": {"Category": "Sides", "Price": 150},
    "Coke (M)": {"Category": "Beverage", "Price": 90},
    "Sprite (M)": {"Category": "Beverage", "Price": 90},
    "McFlurry Oreo": {"Category": "Dessert", "Price": 130},
    "Soft Serve Cone": {"Category": "Dessert", "Price": 45},
    "Cappuccino": {"Category": "Beverage", "Price": 160},
}

STORES = [
    {"Store_ID": "ST001", "City": "Mumbai", "Region": "West"},
    {"Store_ID": "ST002", "City": "Delhi", "Region": "North"},
    {"Store_ID": "ST003", "City": "Bangalore", "Region": "South"},
    {"Store_ID": "ST004", "City": "Kolkata", "Region": "East"},
    {"Store_ID": "ST005", "City": "Pune", "Region": "West"},
]

CHANNELS = ["Dine-In", "Takeaway", "Delivery"]
AGE_GROUPS = ["18-25", "26-35", "36-45", "46+"]
VISIT_TYPES = ["New", "Returning"]

def generate_random_date(start, end):
    delta = end - start
    random_days = random.randrange(delta.days)
    return start + timedelta(days=random_days)

data = []

for _ in range(NUM_ROWS):
    store = random.choice(STORES)
    date = generate_random_date(START_DATE, END_DATE)
    time = (datetime.min + timedelta(minutes=random.randint(0, 1439))).time() # Random time
    
    item_name = random.choice(list(MENU_ITEMS.keys()))
    item_details = MENU_ITEMS[item_name]
    
    quantity = np.random.choice([1, 2, 3, 4, 5], p=[0.5, 0.3, 0.1, 0.05, 0.05])
    
    # Introduce messy data: Negative Quantity (1% chance)
    if random.random() < 0.01:
        quantity = -quantity

    price = item_details["Price"]
    
    # Introduce messy data: Missing Rating (10% chance)
    rating = np.random.choice([1, 2, 3, 4, 5], p=[0.05, 0.1, 0.3, 0.4, 0.15]) 
    if random.random() < 0.1:
        rating = np.nan

    row = {
        "Store_ID": store["Store_ID"],
        "City": store["City"],
        "Region": store["Region"],
        "Order_ID": f"ORD{random.randint(10000, 99999)}",
        "Order_Date": date.strftime("%Y-%m-%d"),
        "Order_Time": time.strftime("%H:%M:%S"),
        "Menu_Item": item_name,
        "Category": item_details["Category"],
        "Price_INR": price,
        "Quantity": quantity,
        "Revenue_INR": price * quantity, # Note: This will be negative if quantity is negative, correct for "raw" data
        "Promo_Code": random.choice(["PROMO45-A", "DEAL20-B", "None", "None", "None"]),
        "Channel": random.choice(CHANNELS),
        "Customer_ID": f"CUST{random.randint(1000, 5000)}",
        "Age_Group": random.choice(AGE_GROUPS) if random.random() > 0.05 else "Unknown", # Missing age
        "Visit_Type": random.choice(VISIT_TYPES),
        "Rating": rating
    }
    data.append(row)

df = pd.DataFrame(data)

# Introduce duplicates: Repeat random rows (2% chance)
num_duplicates = int(NUM_ROWS * 0.02)
duplicates = df.sample(num_duplicates, replace=True)
df = pd.concat([df, duplicates], ignore_index=True)

# Save to CSV
output_path = "mcd_store_sales_raw.csv"
df.to_csv(output_path, index=False)

print(f"Dataset generated with {len(df)} rows at {output_path}")

import pandas as pd
import numpy as np
from scipy import stats

class McdonaldsAnalyzer:
    def __init__(self, filepath="mcd_store_sales_raw.csv"):
        self.filepath = filepath
        self.raw_df = None
        self.df = None

    def load_data(self):
        """Loads data from CSV."""
        try:
            self.raw_df = pd.read_csv(self.filepath)
            print(f"Data loaded successfully. Shape: {self.raw_df.shape}")
            return self.raw_df
        except FileNotFoundError:
            print(f"Error: File {self.filepath} not found.")
            return None

    def clean_data(self):
        """Performs data cleaning operations."""
        if self.raw_df is None:
            print("Data not loaded.")
            return

        df = self.raw_df.copy()

        # 1. Remove Duplicates
        initial_rows = len(df)
        df.drop_duplicates(subset=["Order_ID", "Menu_Item"], inplace=True) # Assuming composite key, or just Order_ID if it was unique per order (which it likely isn't in this flat file structure, actually Order_ID should be unique per transaction but multiple items? No, flat file usually means one row per item. Let's assume Order_ID + Menu_Item is unique-ish, or just drop perfect duplicates)
        # Actually, let's just drop exact row duplicates as per prompt
        df.drop_duplicates(inplace=True)
        print(f"Dropped {initial_rows - len(df)} duplicate rows.")

        # 2. Handle Missing Values
        # Rating -> Median
        median_rating = df['Rating'].median()
        df['Rating'].fillna(median_rating, inplace=True)

        # Age_Group -> "Unknown" (already partly done in generation, but ensure)
        df['Age_Group'].fillna("Unknown", inplace=True)
        
        # 3. Fix Negatives
        # Quantity < 0 -> Absolute value
        df['Quantity'] = df['Quantity'].abs()
        
        # Recalculate Revenue (Price * Quantity) to ensure it's positive and correct
        df['Revenue_INR'] = df['Price_INR'] * df['Quantity']

        self.df = df
        print(f"Data verification completed. Shape: {self.df.shape}")
        return self.df

    def feature_engineering(self):
        """Adds new features for analysis."""
        if self.df is None: return

        df = self.df.copy()

        # Order_Hour from Order_Time
        df['Order_Time'] = pd.to_datetime(df['Order_Time'], format='%H:%M:%S').dt.time
        df['Order_Hour'] = pd.to_datetime(df['Order_Time'].astype(str), format='%H:%M:%S').dt.hour

        # Day_Type (Weekday vs Weekend)
        df['Order_Date'] = pd.to_datetime(df['Order_Date'])
        df['Day_Name'] = df['Order_Date'].dt.day_name()
        df['Day_Type'] = df['Order_Date'].dt.dayofweek.apply(lambda x: 'Weekend' if x >= 5 else 'Weekday')

        # Is_Promo_Used
        df['Is_Promo_Used'] = df['Promo_Code'].apply(lambda x: 0 if pd.isna(x) or x == "None" else 1)
        
        # Clean up 'None' strings in Promo_Code if present
        df['Promo_Code'].replace("None", np.nan, inplace=True)

        self.df = df
        print("Feature engineering completed.")
        return self.df

    def get_kpis(self):
        """Returns dictionary of key business KPIs."""
        if self.df is None: return {}

        total_revenue = self.df['Revenue_INR'].sum()
        total_orders = self.df['Order_ID'].nunique()
        aov = total_revenue / total_orders if total_orders > 0 else 0
        total_items_sold = self.df['Quantity'].sum()
        
        # Peak Hour
        peak_hour = self.df.groupby('Order_Hour')['Revenue_INR'].sum().idxmax()
        
        return {
            "Total Revenue": total_revenue,
            "Total Orders": total_orders,
            "AOV": aov,
            "Total Items Sold": total_items_sold,
            "Peak Hour": peak_hour
        }

    def menu_performance_scoring(self):
        """Calculates menu item scores."""
        if self.df is None: return None

        # Weights
        w_rev = 0.4
        w_vol = 0.4
        w_rat = 0.2

        item_stats = self.df.groupby('Menu_Item').agg({
            'Revenue_INR': 'sum',
            'Quantity': 'sum',
            'Rating': 'mean'
        }).reset_index()

        # Normalize metrics (Min-Max Scaling)
        def normalize(series):
            return (series - series.min()) / (series.max() - series.min())

        item_stats['Norm_Rev'] = normalize(item_stats['Revenue_INR'])
        item_stats['Norm_Vol'] = normalize(item_stats['Quantity'])
        item_stats['Norm_Rat'] = normalize(item_stats['Rating'])

        # Calculate Score
        item_stats['Score'] = (w_rev * item_stats['Norm_Rev']) + \
                              (w_vol * item_stats['Norm_Vol']) + \
                              (w_rat * item_stats['Norm_Rat'])
        
        item_stats = item_stats.sort_values(by='Score', ascending=False)
        return item_stats

    def regional_variance_anova(self):
        """Performs ANOVA test on regional sales."""
        if self.df is None: return None
        
        # Group revenue by region (Note: we need revenue per store or per order for ANOVA, usually per order or daily store sales)
        # Let's do daily store revenue for a more robust test, or order value. The question is "Is average store revenue significantly different".
        # Let's calculate daily revenue per store first
        daily_store_sales = self.df.groupby(['Region', 'Store_ID', 'Order_Date'])['Revenue_INR'].sum().reset_index()
        
        # Create lists of sales for each region
        regions = daily_store_sales['Region'].unique()
        if len(regions) < 2:
            print("Insufficient regions for ANOVA (need at least 2).")
            return None

        region_sales = [daily_store_sales[daily_store_sales['Region'] == r]['Revenue_INR'].values for r in regions]
        
        f_stat, p_value = stats.f_oneway(*region_sales)
        
        return {
            "p_value": p_value,
            "significant": p_value < 0.05,
            "regions": regions.tolist()
        }

if __name__ == "__main__":
    analyzer = McdonaldsAnalyzer()
    analyzer.load_data()
    analyzer.clean_data()
    analyzer.feature_engineering()
    
    print("\nKPIS:", analyzer.get_kpis())
    print("\nTop 5 Menu Items:\n", analyzer.menu_performance_scoring().head())
    print("\nANOVA Result:", analyzer.regional_variance_anova())

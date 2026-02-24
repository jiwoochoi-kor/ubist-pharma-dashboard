import pandas as pd
import numpy as np

def load_data(file_path):
    """
    Loads and processes the sales data from the Excel file (Version with ATC/Ingredient).
    """
    try:
        # Read the file with header=1 (Row 1 determines column names)
        # New File Structure Mappings (based on inspection):
        # Col 0: ATC (Code/Group)
        # Col 1: Product ('제품')
        # Col 4: Seller ('판매사')
        # Col 6: Manufacturer ('제조사')
        # Col 8: KFDA_Code ('식약처 코드')
        # Col 9: Source_Type ('국내/외자')
        # Col 10: Ingredient ('성분')
        # Col 11: Strength ('성분용량')
        # Col 12: Drug_Type ('일반/전문')
        # Col 15: Hospital_Type ('종별')
        # Col 16-21: Sales Amount (2021-2026)
        # Col 22-27: Quantity (2021-2026)
        
        df = pd.read_excel(file_path, engine='openpyxl', header=1)
        
        # Rename Mapping based on Column Index for safety (names might be duplicate like 'ATC')
        # We'll assign standard names to critical columns
        
        cols = df.columns.tolist()
        
        # Rename list directly
        # Note: We rely on position because names like 'ATC', '2021년' are repeated
        
        column_mapping = {
            0: 'ATC_Code',
            1: 'Product',
            4: 'Seller',
            5: 'Seller2',
            6: 'Manufacturer',
            8: 'KFDA_Code',
            9: 'Source_Type',
            10: 'Ingredient',
            11: 'Strength',
            12: 'Drug_Type',
            15: 'Hospital_Type'
        }

        new_col_names = list(cols)
        for idx, name in column_mapping.items():
            if idx < len(new_col_names):
                new_col_names[idx] = name
        
        # Rename Sales/Qty columns
        years = range(2021, 2027)
        sales_start_idx = 16
        qty_start_idx = 22
        
        for i, year in enumerate(years):
            # Sales Amount
            s_idx = sales_start_idx + i
            if s_idx < len(new_col_names):
                new_col_names[s_idx] = f"{year}_Amount"
            
            # Quantity
            q_idx = qty_start_idx + i
            if q_idx < len(new_col_names):
                new_col_names[q_idx] = f"{year}_Qty"

        df.columns = new_col_names
        
        # Fill NaNs
        df['Seller'] = df['Seller'].fillna('Unknown')
        df['Manufacturer'] = df['Manufacturer'].fillna('Unknown')
        df['Ingredient'] = df['Ingredient'].fillna('-')
        df['ATC_Code'] = df['ATC_Code'].fillna('-')
        df['Strength'] = df['Strength'].fillna('-')
        
        # Ensure numeric columns are floats
        for col in df.columns:
            if '_Amount' in col or '_Qty' in col:
                df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
                
        return df

    except Exception as e:
        print(f"Error loading data: {e}")
        return pd.DataFrame()

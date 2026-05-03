"""
Bird Species Observation Analysis
Step 1: Data Cleaning, Preprocessing & Database Creation
"""

import pandas as pd
import sqlite3
import os
import warnings
warnings.filterwarnings('ignore')

# ── PATHS ────────────────────────────────────────────────────────
BASE        = os.path.dirname(os.path.abspath(__file__))
GRASSLAND   = os.path.join(BASE, "Bird_Monitoring_Data_GRASSLAND.XLSX")
FOREST      = os.path.join(BASE, "Bird_Monitoring_Data_FOREST.XLSX")
DB_PATH     = os.path.join(BASE, "bird_observations.db")
CLEANED_CSV = os.path.join(BASE, "bird_cleaned.csv")

SHEETS = ['ANTI','CATO','CHOH','GWMP','HAFE','MANA',
          'MONO','NACE','PRWI','ROCR','WOTR']

PARK_NAMES = {
    'ANTI': 'Antietam National Battlefield',
    'CATO': 'Catoctin Mountain Park',
    'CHOH': 'Chesapeake & Ohio Canal',
    'GWMP': 'George Washington Memorial Parkway',
    'HAFE': 'Harpers Ferry',
    'MANA': 'Manassas National Battlefield',
    'MONO': 'Monocacy National Battlefield',
    'NACE': 'National Capital East Parks',
    'PRWI': 'Prince William Forest Park',
    'ROCR': 'Rock Creek Park',
    'WOTR': 'Wolf Trap National Park'
}

# ── STEP 1: LOAD ALL SHEETS ──────────────────────────────────────
def load_all_sheets():
    print("Loading all sheets from both files...")
    dfs = []
    for sheet in SHEETS:
        df_g = pd.read_excel(GRASSLAND, sheet_name=sheet)
        df_f = pd.read_excel(FOREST,    sheet_name=sheet)
        dfs.extend([df_g, df_f])
    df = pd.concat(dfs, ignore_index=True)
    print(f"  Raw data: {len(df):,} rows, {df.shape[1]} columns")
    return df

# ── STEP 2: CLEAN & PREPROCESS ──────────────────────────────────
def clean_data(df):
    print("\nCleaning data...")
    original_rows = len(df)

    # 1. Remove duplicates
    df = df.drop_duplicates()
    print(f"  After removing duplicates: {len(df):,} rows")

    # 2. Standardize column names
    df.columns = df.columns.str.strip().str.replace(' ', '_')

    # 3. Merge overlapping columns (TaxonCode / NPSTaxonCode)
    if 'TaxonCode' in df.columns and 'NPSTaxonCode' in df.columns:
        df['NPSTaxonCode'] = df['NPSTaxonCode'].fillna(df['TaxonCode'])
        df = df.drop(columns=['TaxonCode'], errors='ignore')

    # 4. Merge Previously_Obs (grassland only) — fill with False for forest
    if 'Previously_Obs' not in df.columns:
        df['Previously_Obs'] = False
    df['Previously_Obs'] = df['Previously_Obs'].fillna(False)

    # 5. Fill Site_Name for grassland (not applicable)
    df['Site_Name'] = df['Site_Name'].fillna('N/A')

    # 6. Handle missing values
    df['Sub_Unit_Code']  = df['Sub_Unit_Code'].fillna('Unknown')
    df['ID_Method']      = df['ID_Method'].fillna('Unknown')
    df['Distance']       = df['Distance'].fillna('Unknown')
    df['Sex']            = df['Sex'].fillna('Undetermined')
    df['AcceptedTSN']    = df['AcceptedTSN'].fillna(0).astype(int)
    df['AOU_Code']       = df['AOU_Code'].fillna('Unknown')
    df['PIF_Watchlist_Status']       = df['PIF_Watchlist_Status'].fillna(False)
    df['Regional_Stewardship_Status']= df['Regional_Stewardship_Status'].fillna(False)
    df['Disturbance']    = df['Disturbance'].fillna('None')
    df['Temperature']    = df['Temperature'].fillna(df['Temperature'].median())
    df['Humidity']       = df['Humidity'].fillna(df['Humidity'].median())
    df['Sky']            = df['Sky'].fillna('Unknown')
    df['Wind']           = df['Wind'].fillna('Unknown')
    df['Initial_Three_Min_Cnt'] = df['Initial_Three_Min_Cnt'].fillna(0).astype(int)

    # 7. Parse Date column
    df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
    df['Month']  = df['Date'].dt.month
    df['Month_Name'] = df['Date'].dt.strftime('%B')
    df['Day_of_Week'] = df['Date'].dt.day_name()
    df['Season'] = df['Month'].map({
        12:'Winter',1:'Winter',2:'Winter',
        3:'Spring',4:'Spring',5:'Spring',
        6:'Summer',7:'Summer',8:'Summer',
        9:'Fall',10:'Fall',11:'Fall'
    }).fillna('Unknown')

    # 8. Parse time columns
    df['Start_Time'] = pd.to_datetime(df['Start_Time'], errors='coerce').dt.strftime('%H:%M')
    df['End_Time']   = pd.to_datetime(df['End_Time'],   errors='coerce').dt.strftime('%H:%M')

    # 9. Add Park Name
    df['Park_Name'] = df['Admin_Unit_Code'].map(PARK_NAMES).fillna('Unknown')

    # 10. Boolean standardization
    df['Flyover_Observed'] = df['Flyover_Observed'].astype(str).str.upper().map(
        {'TRUE':True,'FALSE':False,'1':True,'0':False}).fillna(False)
    df['PIF_Watchlist_Status'] = df['PIF_Watchlist_Status'].astype(str).str.upper().map(
        {'TRUE':True,'FALSE':False,'1':True,'0':False}).fillna(False)
    df['Regional_Stewardship_Status'] = df['Regional_Stewardship_Status'].astype(str).str.upper().map(
        {'TRUE':True,'FALSE':False,'1':True,'0':False}).fillna(False)

    # 11. Strip whitespace from string columns
    str_cols = df.select_dtypes(include='object').columns
    for col in str_cols:
        df[col] = df[col].astype(str).str.strip()

    # 12. Drop rows with no species name
    df = df.dropna(subset=['Common_Name'])
    df = df[df['Common_Name'] != 'nan']

    print(f"  Final clean rows: {len(df):,} (removed {original_rows - len(df):,} rows)")
    print(f"  Missing values remaining: {df.isnull().sum().sum()}")
    return df

# ── STEP 3: SAVE TO CSV ─────────────────────────────────────────
def save_csv(df):
    df.to_csv(CLEANED_CSV, index=False)
    print(f"\nCleaned CSV saved: {CLEANED_CSV}")

# ── STEP 4: STORE IN SQLite ──────────────────────────────────────
def store_in_db(df):
    print("\nStoring in SQLite database...")
    conn = sqlite3.connect(DB_PATH)
    df.to_sql('bird_observations', conn, if_exists='replace', index=False)

    # Create useful indexes
    conn.execute("CREATE INDEX IF NOT EXISTS idx_admin ON bird_observations(Admin_Unit_Code)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_location ON bird_observations(Location_Type)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_species ON bird_observations(Common_Name)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_year ON bird_observations(Year)")
    conn.commit()

    count = pd.read_sql("SELECT COUNT(*) as c FROM bird_observations", conn)["c"][0]
    print(f"  Stored {count:,} records in database")
    conn.close()

# ── STEP 5: PRINT SUMMARY ───────────────────────────────────────
def print_summary(df):
    print("\n" + "="*60)
    print("DATASET SUMMARY")
    print("="*60)
    print(f"Total observations : {len(df):,}")
    print(f"Unique species     : {df['Common_Name'].nunique()}")
    print(f"Admin units        : {df['Admin_Unit_Code'].nunique()}")
    print(f"Location types     : {df['Location_Type'].unique()}")
    print(f"Years              : {sorted(df['Year'].dropna().unique())}")
    print(f"Seasons            : {df['Season'].unique()}")
    print(f"Observers          : {df['Observer'].nunique()}")
    temp = pd.to_numeric(df['Temperature'], errors='coerce')
    hum  = pd.to_numeric(df['Humidity'],    errors='coerce')
    print(f"Temperature range  : {temp.min():.1f}°C – {temp.max():.1f}°C")
    print(f"Humidity range     : {hum.min():.1f}% – {hum.max():.1f}%")
    print(f"Watchlist species  : {df[df['PIF_Watchlist_Status']==True]['Common_Name'].nunique()}")
    print(f"Flyover observed   : {df['Flyover_Observed'].sum():,}")
    print("="*60)

if __name__ == "__main__":
    df_raw = load_all_sheets()
    df     = clean_data(df_raw)
    save_csv(df)
    store_in_db(df)
    print_summary(df)
    print("\n✅ Data preparation complete!")

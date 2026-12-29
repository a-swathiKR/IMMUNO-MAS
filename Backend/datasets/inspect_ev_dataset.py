
import pandas as pd

file_path = file_path = "../data/raw/automotive/IEA_Sales_Data.csv"

df = pd.read_csv(file_path)

print("\n--- DATASET SHAPE ---")
print(df.shape)

print("\n--- COLUMN INFORMATION ---")
print(df.info())

print("\n--- FIRST 10 RECORDS ---")
print(df.head(10))

print("\n--- DATA CATEGORIES ---")
print(df["category"].value_counts())

print("\n--- AVAILABLE REGIONS ---")
print(sorted(df["region"].unique()))

print("\n--- AVAILABLE PARAMETERS ---")
print(df["parameter"].unique())

print("\n--- INDIA DATA ---")
india_df = df[df["region"] == "India"]
print(india_df.head(10))

print("\n--- MISSING VALUES ---")
print(df.isnull().sum())

print("\n--- DUPLICATE ROWS ---")
print(df.duplicated().sum())

import glob
import pandas as pd

# Show full email text in the output
pd.set_option("display.max_colwidth", 80)

# Find the CSV file inside the data folder
files = glob.glob("data/*.csv")
if not files:
    print("No CSV file found in the data folder.")
    raise SystemExit

path = files[0]
print("Loading file:", path)

# latin-1 can read almost any text file without errors
df = pd.read_csv(path, encoding="latin-1")

print("\nNumber of rows (emails) and columns:", df.shape)

print("\nColumn names:")
print(list(df.columns))

print("\nFirst 3 rows:")
print(df.head(3))

print("\nMissing values in each column:")
print(df.isnull().sum())

print("\nCounts for columns with only a few different values:")
for column in df.columns:
    if df[column].nunique() < 10:
        print("\n" + column + ":")
        print(df[column].value_counts())
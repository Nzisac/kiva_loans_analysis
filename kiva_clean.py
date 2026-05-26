## Kiva Loans Data Cleaning Script ##
# Step 1: Load the data and inspect it
from gettext import install

import pandas as pd



df = pd.read_csv("kiva_loans.csv", low_memory=False)

print(df.shape)          # rows and columns
print(df.dtypes)         # column data types
print(df.head(3))        # first 3 rows
print(df.isnull().sum()) # null count per column

# Step 2: Fix Date Columns
date_cols = ['posted_time', 'disbursed_time', 'funded_time']

for col in date_cols:
    df[col] = pd.to_datetime(df[col], utc=True, errors="coerce").dt.tz_convert(None)

df.rename(columns={'date': 'post_year'}, inplace=True)


# Step 3: Fix Numeric Columns
df["funded_amount"]  = pd.to_numeric(df["funded_amount"],  errors="coerce")
df["loan_amount"]    = pd.to_numeric(df["loan_amount"],    errors="coerce")
df["term_in_months"] = pd.to_numeric(df["term_in_months"], errors="coerce")
df["lender_count"]   = pd.to_numeric(df["lender_count"],   errors="coerce")
df["partner_id"]     = pd.to_numeric(df["partner_id"],     errors="coerce")

# Step 4: Handle Nulls
# region: missing just means location wasn't recorded
df['region'] = df["region"].fillna("Unknown")
# use: loan purpose wasn't entered
df['use'] = df["use"].fillna("Not Specified")
# borrower_genders:: not captured
df['borrower_genders'] = df["borrower_genders"].fillna("Unknown")
#tags: no tags applied - fill with empty string
df['tags'] = df["tags"].fillna("")

# Step 5: Clean Text Columns
# Remove invisible leading/trailing whitespace and standardize case
text_cols = ['activity', 'sector', 'country', 'country_code', 'region', 'currency', 'use']
for col in text_cols:
    df[col] = df[col].astype(str).str.strip() # Convert to string, trim whitespace, and title case
for col in ["activity", "sector", "country"]:
    df[col] = df[col].str.title()
df["repayment_interval"] = df["repayment_interval"].str.lower().str.strip()

# Step 6: Add Calculated Columns
# How much of the loan was funded?
df['funding_gap'] = df['loan_amount'] - df['funded_amount']

# Proportion funded
df['funding_rate'] = (df['funded_amount'] / df['loan_amount']).clip(upper=1.0).round(2)

# Simple yes/no flag for fully funded loans
df['fully_funded'] = (df['funding_gap'] == 0).map({True: "Yes", False: "No"})

# How many days from posting to fully funded
df['days_to_fund'] = (df['funded_time'] - df['posted_time']).dt.days

# Month number and name for seasonality analysis
df['post_month'] = df['posted_time'].dt.month
df['post_month_name'] = df['posted_time'].dt.strftime("%B")

#Loan size segments for grouping
def loan_bucket(amount):
   if amount < 200:     return "Micro (<200)"
   elif amount < 500:   return "Small (200-499)"
   elif amount < 2000:  return "Medium (500-1999)"
   else:                return "Large($2000+)"
                         
df['loan_size_bucket'] = df['loan_amount'].apply(loan_bucket)

# Term length segments
def term_bucket(months):
    if pd.isna(months):     return "Unknown"
    if months <= 6:         return "Short (<=6 months)"
    elif months <= 14:      return "Medium (7-14 months)"
    else:                   return "Long (15+ months)"

df['term_bucket'] = df['term_in_months'].apply(term_bucket)

# Step 7: Clean the borrower_genfers column
def classify_gender(raw):
    if not raw or raw == "Unknown":
        return "Unknown"
    genders = {g.strip().lower() for g in raw.split(",")}
    if genders == {"female"}:       return "Female"
    elif genders == {"male"}:       return "Male"
    elif "female" in genders:       return "Mixed Group"
    else:                           return "Unknown"

def count_borrowers(raw):
    if not raw or raw == "Unknown":
        return 0
    return len([g for g in raw.split(",") if g.strip()])

df['gender_group'] = df['borrower_genders'].apply(classify_gender)
df["borrower_count"] = df["borrower_genders"].apply(count_borrowers).astype(int)
df['gender_group']   = df['borrower_genders'].apply(classify_gender)
df['borrower_count'] = df['borrower_genders'].apply(count_borrowers)
df['borrower_count'] = df['borrower_count'].fillna(0).astype(int)  #

# Step 8: Parse the tags column
def has_tag(raw_tags, tag):
    return 1 if tag.lower() in raw_tags.lower() else 0

df["tag_woman_owned"]   = df["tags"].apply(lambda x: has_tag(x, "Woman Owned Biz"))
df["tag_parent"]        = df["tags"].apply(lambda x: has_tag(x, "Parent"))
df["tag_sustainable"]   = df["tags"].apply(lambda x: has_tag(x, "Sustainable Ag"))
df["tag_user_favorite"] = df["tags"].apply(lambda x: has_tag(x, "user_favorite"))
df["tag_volunteer_pick"]= df["tags"].apply(lambda x: has_tag(x, "volunteer_pick"))
df["has_any_tag"]       = (df["tags"] != "").astype(int)

# ── DATE-ONLY COLUMNS FOR POWER BI RELATIONSHIPS ─────────────────
df["posted_date"]    = df["posted_time"].dt.date
df["disbursed_date"] = df["disbursed_time"].dt.date
df["funded_date"]    = df["funded_time"].dt.date

# Step 9: Verify & Export
print("Final shape:", df.shape)
print("gender_group values:", df["gender_group"].value_counts().to_dict())
print("borrower_count dtype:", df["borrower_count"].dtype)
print("posted_date sample:", df["posted_date"].head(3).tolist())

# Export the cleaned DataFrame to an Excel file
df.to_csv("kiva_loans_final.csv", index=False)
print("Done! File saved.")

from sqlalchemy import create_engine

# Create SQLite database in the same folder as your script
from sqlalchemy import create_engine
from sqlalchemy.types import Integer, Float, Text

# Define column types explicitly — prevents binary/BLOB issue
dtype_map = {
    "id":                Integer(),
    "funded_amount":     Float(),
    "loan_amount":       Float(),
    "term_in_months":    Float(),
    "lender_count":      Float(),
    "partner_id":        Float(),
    "funding_gap":       Float(),
    "funding_rate":      Float(),
    "days_to_fund":      Float(),
    "post_month":        Integer(),
    "post_year":         Integer(),
    "borrower_count":    Integer(),
    "has_any_tag":       Integer(),
    "tag_woman_owned":   Integer(),
    "tag_parent":        Integer(),
    "tag_sustainable":   Integer(),
    "tag_user_favorite": Integer(),
    "tag_volunteer_pick":Integer(),
    # Everything else defaults to Text automatically
}

# Convert date columns to plain strings before writing
for col in ["posted_date", "disbursed_date", "funded_date"]:
    df[col] = df[col].astype(str).replace("nan", "")

engine = create_engine("sqlite:///kiva_loans.db")
df.to_sql("kiva_loans", con=engine, if_exists="replace", 
          index=False, dtype=dtype_map)
print("Done! kiva_loans.db saved.")
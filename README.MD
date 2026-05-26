# Kiva Loans Data Analysis
### Uncovering Borrowing Trends with a Focus on Women Borrowers

![Power BI Dashboard](kiva_loans_dashboard.png)
---

## Table of Contents
- [Project Overview](#project-overview)
- [Dataset](#dataset)
- [Tools Used](#tools-used)
- [Data Cleaning Process](#data-cleaning-process)
- [Key Insights](#key-insights)
- [Dashboard](#dashboard)
- [How to Run](#how-to-run)
- [Reflections](#reflections)

---

## Project Overview

Kiva is a non-profit peer-to-peer lending platform that connects borrowers in developing countries with lenders around the world. A loan as small as $25 can help a woman in Kenya buy livestock, or a mother in the Philippines expand her small food business.

This project analyses 671,000 Kiva loans across 87 countries from 2014 to 2017, with a focus on understanding **who borrows, how much, and how quickly loans get funded** — with particular emphasis on women entrepreneurs.

**Key questions explored:**
- What proportion of Kiva borrowers are women, and how does this vary by sector and country?
- Do women receive smaller loans than men in the same sectors?
- Which countries have the highest female borrower activity?
- How has lending grown over time, and does gender influence funding speed?

---

## Dataset

| Property | Detail |
|---|---|
| Source | [Kiva.org via Kaggle](https://www.kaggle.com/datasets/gaborfodor/kiva-dataset) |
| File size | 173MB |
| Rows | 671,205 |
| Columns | 20 (original) → 35 (after cleaning & enrichment) |
| Time period | 2014 – 2017 |
| Countries | 87 |

**Original columns:**
`id`, `funded_amount`, `loan_amount`, `activity`, `sector`, `use`, `country_code`, `country`, `region`, `currency`, `partner_id`, `posted_time`, `disbursed_time`, `funded_time`, `term_in_months`, `lender_count`, `tags`, `borrower_genders`, `repayment_interval`, `date`

---

## Tools Used

| Tool | Purpose |
|---|---|
| Python (Pandas) | Data cleaning, transformation and feature engineering |
| SQLite | Structured data storage for reliable Power BI ingestion |
| SQLAlchemy | Python-to-SQLite connection |
| Power BI Desktop | Interactive dashboard and visualisation |

---

## Data Cleaning Process

The raw dataset had several quality issues that required careful handling before analysis.

### Issues Found

| Column | Issue | Resolution |
|---|---|---|
| `posted_time`, `disbursed_time`, `funded_time` | Stored as timezone-aware strings | Converted to datetime, stripped timezone |
| `funded_time` | 48,331 nulls (unfunded loans) | Left as null — correctly represents unfunded loans |
| `tags` | 171,416 nulls, comma-separated values | Filled with empty string; commas replaced with spaces |
| `region` | 56,800 nulls | Filled with "Unknown" |
| `borrower_genders` | 4,221 nulls, raw comma-separated list | Filled with "Unknown"; parsed into `gender_group` |
| `use` | 4,232 nulls | Filled with "Not Specified" |
| `funded_amount` | 2 rows where funded > loan amount | Capped `funding_rate` at 1.0 |
| `use` column | 1 row with illegal backspace characters (`\x08`) | Stripped all control characters |

### Feature Engineering

16 new columns were added to enrich the dataset for analysis:

```
funding_gap        → loan_amount - funded_amount
funding_rate       → funded_amount / loan_amount (capped at 1.0)
fully_funded       → Yes / No flag
days_to_fund       → Days from posted_date to funded_date
post_month         → Month number for seasonality analysis
post_month_name    → Month name (Jan, Feb...)
loan_size_bucket   → Micro / Small / Medium / Large
term_bucket        → Short / Medium / Long
gender_group       → Female / Male / Mixed Group / Unknown
borrower_count     → Number of borrowers per loan
tag_woman_owned    → 1/0 flag
tag_parent         → 1/0 flag
tag_sustainable    → 1/0 flag
tag_user_favorite  → 1/0 flag
tag_volunteer_pick → 1/0 flag
has_any_tag        → 1/0 flag
```

### Why SQLite?

The cleaned dataset (671k rows, 35 columns) caused persistent type detection errors when loaded into Power BI as a CSV — numeric columns were misread as binary, and date columns caused `DataFormat.Error` on load. Exporting to a SQLite database with explicitly defined column types resolved all loading issues cleanly.

```python
# Column types defined explicitly — no ambiguity for Power BI
int_cols   = {"id", "term_in_months", "lender_count", "post_year", ...}
float_cols = {"funded_amount", "loan_amount", "funding_rate", ...}
# All remaining columns default to TEXT
```

---

## Key Insights

### 1. Women Dominate Kiva Borrowing — But Receive Smaller Loans
**77% of all Kiva borrowers are women.** Despite this, women receive smaller average loan sizes than men across most sectors. The gap is most visible in Entertainment, Wholesale and Clothing — sectors where male borrowers receive up to 40% larger loans on average.

### 2. Loans Fund Remarkably Fast
The average loan is fully funded in **14.2 days** from posting. 92.8% of all loans are fully funded, which is a testament to the strength of Kiva's global lender community.

### 3. The Philippines and Kenya Lead Female Borrowing
The Philippines accounts for the largest share of female borrower activity, followed by Kenya and El Salvador. These three countries alone represent over 40% of all female loans on the platform.

### 4. Consistent Growth in Female Lending 2014–2016
Female loan volume grew steadily from 2014 to a peak in 2016, with a slight decline in 2017. Male borrowing followed a similar trend but at roughly one-third of the volume throughout.

### 5. Agriculture and Food Are the Core of Women's Borrowing on Kiva
Agriculture (27%) and Food (20%) together account for nearly half of all female loans, reflecting the critical role women play in food security and small-scale agriculture in developing economies.

---

## Dashboard

The Power BI dashboard is a single-page layout built around the women entrepreneurship narrative.

| Visual | Purpose |
|---|---|
| KPI Cards | Total loans, total funded, avg loan size, % fully funded |
| Donut Chart | Gender breakdown of all loans |
| Clustered Bar Chart | Avg loan size by sector and gender — shows the funding gap |
| Line Chart | Loan volume by year and gender — shows growth trends |
| Bar Chart | Top countries by female loan volume |
| Slicers | Filter by year and sector |

**To view the dashboard:** Download the `.pbix` file and open in Power BI Desktop (free download at [powerbi.microsoft.com](https://powerbi.microsoft.com)).

---

## How to Run

### 1. Clone the repository
```bash
git clone https://github.com/your-username/kiva-loans-analysis.git
cd kiva-loans-analysis
```

### 2. Install dependencies
```bash
pip install pandas sqlalchemy
```

### 3. Download the dataset
Download `kiva_loans.csv` from [Kaggle](https://www.kaggle.com/datasets/gaborfodor/kiva-dataset) and place it in the project folder.

### 4. Run the cleaning script
```bash
python kiva_clean.py
```
This generates `kiva_loans.db` in the same folder.

### 5. Connect Power BI
- Install the [SQLite ODBC driver](http://www.ch-werner.de/sqliteodbc/)
- Set up a System DSN named `KivaLoans` pointing to `kiva_loans.db`
- Open `kiva_dashboard.pbix` in Power BI Desktop

---

## Reflections

This project was as much a lesson in persistence as it was in data analytics. A few honest takeaways:

**What I learned technically:**
- Large datasets (173MB+) expose edge cases that small datasets don't — illegal characters, timezone-aware datetimes, and CSV comma conflicts all required specific fixes
- SQLite is a far more reliable data source for Power BI than flat files for datasets of this size
- Explicit column typing at the export stage saves significant debugging time downstream

**What the data reinforced:**
- Kiva's model works. A 92.8% funding rate across 671,000 loans is extraordinary
- The gender lending gap is real even within a platform built around financial inclusion — women borrow more frequently but for smaller amounts
- Data tells human stories. Behind every one of these 671,000 rows is a person trying to build something

---

## About Me

I am a financial management professional currently building skills in data analytics through the Power Learning Project (PLP) Software Development Programme. This project is part of my journey to apply data skills in support of women entrepreneurs and financial inclusion.

📧 [nzisacmwanzia@gmail.com]
💼 [www.linkedin.com/in/nzisa-mwanzia]
🐙 [https://github.com/Nzisac]

---

*Dataset sourced from Kiva.org via Kaggle. This project is for educational and portfolio purposes only.*
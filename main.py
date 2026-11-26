import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

print("AI DATA ANALYST AGENT")

# Step 1: Load the CSV dataset
df = pd.read_csv("data/sales.csv")

# Step 2: Display the dataset
print("\nOur Sales Dataset:")
print(df)

# Step 3: Display dataset information
print("\nDataset Shape:")
print(df.shape)

print("\nColumn Names:")
print(df.columns.tolist())


# Step 4: First look at the data
print("\nFirst 5 Rows:")
print(df.head())

# Step 5: Dataset information
print("\nDataset Information:")
df.info()

# Step 6: Statistical summary
print("\nStatistical Summary:")
print(df.describe())

print("\nFirst 3 Rows:")
print(df.head(3))


# STEP 7: DATA QUALITY CHECK

print("\n========== DATA QUALITY REPORT ==========")

# 1. Check missing values
print("\nMissing Values:")
print(df.isnull().sum())

# 2. Check duplicate records
print("\nDuplicate Records:")
print(df.duplicated().sum())

# 3. Check data types
print("\nData Types:")
print(df.dtypes)

# 4. Check unique values
print("\nUnique Values:")
print(df.nunique())

print("\n========== REPORT COMPLETED ==========")


# STEP 8: CREATE A MESSY TEST DATASET

print("\n========== MESSY DATA TEST ==========")

# Create a copy of original dataset
messy_df = df.copy()

# Introduce a missing Sales value
messy_df.loc[0, "Sales"] = np.nan

# Introduce a duplicate row
messy_df = pd.concat(
    [messy_df, messy_df.iloc[[1]]],
    ignore_index=True
)

# Check missing values
print("\nMissing Values:")
print(messy_df.isnull().sum())

# Check duplicate records
print("\nDuplicate Records:")
print(messy_df.duplicated().sum())

# STEP 9: CLEAN THE TEST DATASET

cleaned_df = messy_df.copy()

# Remove duplicate rows
cleaned_df = cleaned_df.drop_duplicates()

# Fill missing Sales with median
cleaned_df["Sales"] = cleaned_df["Sales"].fillna(
    cleaned_df["Sales"].median()
)

# Final report
print("\n========== CLEANING RESULTS ==========")

print("Rows before cleaning:", messy_df.shape[0])
print("Rows after cleaning:", cleaned_df.shape[0])

print("\nMissing Values After Cleaning:")
print(cleaned_df.isnull().sum())

print("\nDuplicates After Cleaning:")
print(cleaned_df.duplicated().sum())

# Load original dataset again
raw_df = pd.read_csv("data/sales.csv")
# Load original dataset again
raw_df = pd.read_csv("data/sales.csv")

print("\nOriginal Dataset Rows:", len(raw_df))
print("\nOriginal Dataset:")
print(raw_df)

# Create a separate copy
messy_df = raw_df.copy()

print("\nDUPLICATE REMOVAL TEST")
print("Rows before cleaning:", len(raw_df))

# Remove duplicates
messy_df = messy_df.drop_duplicates()

print("Rows after cleaning:", len(messy_df))
print("Remaining duplicates:", messy_df.duplicated().sum())
# Create a test dataset with one duplicate
test_df = pd.concat([raw_df, raw_df.iloc[[0]]], ignore_index=True)

print("\nBEFORE DUPLICATE REMOVAL:")
print("Rows:", len(test_df))
print("Duplicates:", test_df.duplicated().sum())

# Remove duplicates
test_df = test_df.drop_duplicates()

print("\nAFTER DUPLICATE REMOVAL:")
print("Rows:", len(test_df))
print("Duplicates:", test_df.duplicated().sum())

# MISSING VALUE ANALYSIS

print("\n========== MISSING VALUE ANALYSIS ==========")

# 1. Check missing values column-wise
print("\nMissing values in each column:")
print(raw_df.isnull().sum())

# 2. Count total missing values
total_missing = raw_df.isnull().sum().sum()

print("\nTotal missing values:", total_missing)

# 3. Calculate missing value percentage
missing_percentage = (raw_df.isnull().sum() / len(raw_df)) * 100

print("\nMissing Value Percentage:")
print(missing_percentage)

# STEP 10: CREATE A MISSING VALUE TEST

test_missing_df = raw_df.copy()

# Make Sales value missing in first row
test_missing_df.loc[0, "Sales"] = np.nan

print("\n========== MISSING VALUE TEST ==========")

print("\nOriginal Sales Column:")
print(raw_df["Sales"])

print("\nSales Column After Creating Missing Value:")
print(test_missing_df["Sales"])

print("\nMissing Values:")
print(test_missing_df.isnull().sum())

# STEP 11: FILL MISSING VALUES USING MEDIAN

cleaned_missing_df = test_missing_df.copy()

# Calculate median of Sales column
sales_median = cleaned_missing_df["Sales"].median()

print("\nSales Median:", sales_median)

# Fill missing Sales value
cleaned_missing_df["Sales"] = cleaned_missing_df["Sales"].fillna(sales_median)

print("\nSales Column After Filling Missing Value:")
print(cleaned_missing_df["Sales"])

# Verify missing values
print("\nMissing Values After Cleaning:")
print(cleaned_missing_df.isnull().sum())

# STEP 12: DUPLICATE RECORD DETECTION

# Create a copy of original dataset
duplicate_df = raw_df.copy()

# Add one duplicate row
duplicate_df = pd.concat(
    [duplicate_df, duplicate_df.iloc[[0]]],
    ignore_index=True
)

print("\n========== DUPLICATE RECORD TEST ==========")

# Count total rows
print("\nTotal Rows:", len(duplicate_df))

# Detect duplicate records
print("Duplicate Records:", duplicate_df.duplicated().sum())

# Remove duplicate records
duplicate_df = duplicate_df.drop_duplicates()

# Verify after removal
print("\nAfter Removing Duplicates:")
print("Total Rows:", len(duplicate_df))
print("Duplicate Records:", duplicate_df.duplicated().sum())



# STEP 13: EXPLORATORY DATA ANALYSIS (EDA)

print("\n========== BASIC SALES ANALYSIS ==========")

# 1. Calculate Total Sales
total_sales = raw_df["Sales"].sum()
print("\nTotal Sales:", total_sales)

# 2. Calculate Average Sales
average_sales = raw_df["Sales"].mean()
print("Average Sales:", average_sales)

# 3. Find Highest Sales
highest_sales = raw_df["Sales"].max()
print("Highest Sales:", highest_sales)

# 4. Find Lowest Sales
lowest_sales = raw_df["Sales"].min()
print("Lowest Sales:", lowest_sales)


# STEP 14: SALES BY PRODUCT ANALYSIS

print("\n========== SALES BY PRODUCT ==========")

# Calculate sales for each product
product_sales = raw_df.groupby("Product")["Sales"].sum()

# Sort products from highest to lowest sales
product_sales = product_sales.sort_values(ascending=False)

print("\nProduct-wise Sales:")
print(product_sales)

# Find the best-selling product by sales value
best_product = product_sales.idxmax()

print("\nBest Performing Product:", best_product)
print("Sales Generated:", product_sales.max())


# STEP 15: SALES BY CATEGORY

print("\n========== SALES BY CATEGORY ==========")

category_sales = raw_df.groupby("Category")["Sales"].sum()

category_sales = category_sales.sort_values(ascending=False)

print("\nCategory-wise Sales:")
print(category_sales)

# Find the highest performing category
best_category = category_sales.idxmax()

print("\nBest Performing Category:", best_category)
print("Category Sales:", category_sales.max())


# STEP 16: SALES BY REGION

print("\n========== SALES BY REGION ==========")

region_sales = raw_df.groupby("Region")["Sales"].sum()

region_sales = region_sales.sort_values(ascending=False)

print("\nRegion-wise Sales:")
print(region_sales)

# Find the best performing region
best_region = region_sales.idxmax()

print("\nBest Performing Region:", best_region)
print("Regional Sales:", region_sales.max())

# STEP 17: PRODUCT-WISE SALES CHART

print("\n========== CREATING SALES CHART ==========")

# Create a bar chart
plt.figure(figsize=(10, 5))

plt.bar(product_sales.index, product_sales.values)

# Add chart title and labels
plt.title("Product-wise Sales Analysis")
plt.xlabel("Products")
plt.ylabel("Sales Amount")

# Rotate product names
plt.xticks(rotation=45)

# Display chart
plt.tight_layout()
plt.show()


# STEP 18: CATEGORY-WISE SALES CHART

print("\n========== CATEGORY SALES CHART ==========")

plt.figure(figsize=(8, 5))

plt.bar(
    category_sales.index,
    category_sales.values
)

plt.title("Category-wise Sales Analysis")
plt.xlabel("Category")
plt.ylabel("Total Sales")

plt.tight_layout()
plt.show()


# STEP 19: REGION-WISE SALES CHART

print("\n========== REGION SALES CHART ==========")

plt.figure(figsize=(8, 5))

plt.bar(
    region_sales.index,
    region_sales.values
)

plt.title("Region-wise Sales Analysis")
plt.xlabel("Region")
plt.ylabel("Total Sales")

plt.tight_layout()
plt.show()


# STEP 20: AUTOMATIC BUSINESS INSIGHTS

print("\n========== BUSINESS INSIGHTS REPORT ==========")

# Calculate category contribution
category_percentage = (category_sales.max() / total_sales) * 100

# Calculate regional contribution
region_percentage = (region_sales.max() / total_sales) * 100

# Generate business insights
print("\n1. Total Revenue:", total_sales)

print("\n2. Best Selling Product:", best_product)

print("\n3. Best Performing Category:", best_category)

print("\n4. Best Performing Region:", best_region)

print("\n5. Category Contribution:", round(category_percentage, 2), "%")

print("\n6. Regional Contribution:", round(region_percentage, 2), "%")

print("\n========== AUTOMATED REPORT COMPLETED ==========")

# STEP 21: CREATE A REUSABLE FUNCTION

def calculate_total_sales(df):

    total = df["Sales"].sum()

    return total


# Call the function
result = calculate_total_sales(raw_df)

print("\n========== FUNCTION OUTPUT ==========")
print("Total Sales:", result)
result = calculate_total_sales(duplicate_df)

print("\n========== FUNCTION OUTPUT ==========")
print("Total Sales:", result)
# STEP 22: FLEXIBLE FUNCTION

def calculate_column_total(df, column_name):

    total = df[column_name].sum()

    return total


# Calculate total sales
sales_total = calculate_column_total(raw_df, "Sales")

# Calculate total quantity
quantity_total = calculate_column_total(raw_df, "Quantity")

print("\n========== FLEXIBLE FUNCTION OUTPUT ==========")

print("Total Sales:", sales_total)
print("Total Quantity:", quantity_total)


# STEP 23: AUTOMATIC DATASET SUMMARY

def dataset_summary(df):

    print("\n========== DATASET SUMMARY ==========")

    # Total rows
    print("\nTotal Rows:", df.shape[0])

    # Total columns
    print("Total Columns:", df.shape[1])

    # Column names
    print("\nColumn Names:")
    print(df.columns.tolist())

    # Missing values
    print("\nMissing Values:")
    print(df.isnull().sum())

    # Duplicate records
    print("\nDuplicate Records:", df.duplicated().sum())


# Call the function
dataset_summary(raw_df)

# STEP 24: RETURN DATASET SUMMARY

def dataset_summary(df):

    summary = {
        "Total Rows": df.shape[0],
        "Total Columns": df.shape[1],
        "Column Names": df.columns.tolist(),
        "Missing Values": df.isnull().sum().to_dict(),
        "Duplicate Records": int(df.duplicated().sum())
    }

    return summary


# Call the function
report = dataset_summary(raw_df)

print("\n========== DATASET SUMMARY ==========")

print(report)

# STEP 25: ACCESS DICTIONARY VALUES

print("\n========== SELECTED REPORT VALUES ==========")

print("Total Rows:", report["Total Rows"])

print("Total Columns:", report["Total Columns"])

print("Missing Values:", report["Missing Values"])

print("Duplicate Records:", report["Duplicate Records"])


# STEP 26: AUTOMATIC DATA QUALITY STATUS

def check_data_quality(report):

    missing_values = sum(report["Missing Values"].values())

    duplicates = report["Duplicate Records"]

    if missing_values == 0 and duplicates == 0:
        status = "Dataset is Clean"

    else:
        status = "Dataset Needs Cleaning"

    return status


# Call the function
quality_status = check_data_quality(report)

print("\n========== DATA QUALITY STATUS ==========")

print(quality_status)


# STEP 27: AUTOMATIC CLEANING RECOMMENDATIONS

def cleaning_recommendations(report):

    recommendations = []

    missing_values = sum(report["Missing Values"].values())
    duplicates = report["Duplicate Records"]

    if missing_values > 0:
        recommendations.append(
            "Check missing values and decide whether to fill or remove them."
        )

    if duplicates > 0:
        recommendations.append(
            "Review duplicate records and remove unwanted duplicates."
        )

    if len(recommendations) == 0:
        recommendations.append(
            "No cleaning required. Dataset looks clean."
        )

    return recommendations


# Call the function
recommendations = cleaning_recommendations(report)

print("\n========== CLEANING RECOMMENDATIONS ==========")

for recommendation in recommendations:
    print("-", recommendation)


# STEP 28: TEST WITH MESSY DATA

messy_df = raw_df.copy()

# Introduce missing value
messy_df.loc[0, "Sales"] = np.nan

# Add duplicate record
messy_df = pd.concat(
    [messy_df, messy_df.iloc[[1]]],
    ignore_index=True
)

# Generate report for messy dataset
messy_report = dataset_summary(messy_df)

# Check data quality
messy_status = check_data_quality(messy_report)

# Generate recommendations
messy_recommendations = cleaning_recommendations(messy_report)

print("\n========== MESSY DATASET ANALYSIS ==========")

print("Data Quality Status:", messy_status)

print("\nCleaning Recommendations:")

for recommendation in messy_recommendations:
    print("-", recommendation)


# STEP 29: AUTOMATIC DATA CLEANING ENGINE

def clean_dataset(df):

    # Create a separate copy
    cleaned_df = df.copy()

    # Remove duplicate rows
    cleaned_df = cleaned_df.drop_duplicates()

    # Fill missing numerical values with median
    for column in cleaned_df.select_dtypes(include="number").columns:

        median_value = cleaned_df[column].median()

        cleaned_df[column] = cleaned_df[column].fillna(median_value)

    return cleaned_df


# Clean the messy dataset
cleaned_data = clean_dataset(messy_df)

print("\n========== AUTOMATIC CLEANING RESULTS ==========")

print("Rows Before Cleaning:", len(messy_df))
print("Rows After Cleaning:", len(cleaned_data))

print("\nMissing Values After Cleaning:")
print(cleaned_data.isnull().sum())

print("\nDuplicate Records After Cleaning:")
print(cleaned_data.duplicated().sum())


# STEP 30: VALIDATE CLEANED DATA

print("\n========== DATA VALIDATION ==========")

# Check original dataset
print("\nOriginal Dataset Rows:", len(raw_df))

# Check messy dataset
print("Messy Dataset Rows:", len(messy_df))

# Check cleaned dataset
print("Cleaned Dataset Rows:", len(cleaned_data))

# Verify missing values
total_missing = cleaned_data.isnull().sum().sum()

print("\nTotal Missing Values:", total_missing)

# Verify duplicates
total_duplicates = cleaned_data.duplicated().sum()

print("Total Duplicate Records:", total_duplicates)

# Final validation
if total_missing == 0 and total_duplicates == 0:
    print("\nValidation Status: PASSED")

else:
    print("\nValidation Status: FAILED")


# STEP 31: EXPORT CLEANED DATASET

# Save cleaned data into a new CSV file
cleaned_data.to_csv(
    "data/cleaned_sales.csv",
    index=False
)

print("\n========== EXPORT COMPLETED ==========")

print("Cleaned dataset saved successfully!")

print("File Location: data/cleaned_sales.csv")


# STEP 32: VERIFY EXPORTED DATASET

# Load the exported CSV file again
verified_df = pd.read_csv("data/cleaned_sales.csv")

print("\n========== EXPORTED FILE VERIFICATION ==========")

# Display dataset
print("\nReloaded Dataset:")
print(verified_df)

# Check dataset shape
print("\nDataset Shape:", verified_df.shape)

# Check missing values
print("\nMissing Values:")
print(verified_df.isnull().sum())

# Check duplicates
print("\nDuplicate Records:", verified_df.duplicated().sum())


# STEP 33: SALES ANALYSIS REPORT

def sales_analysis_report(df):

    report = {
        "Total Sales": df["Sales"].sum(),
        "Average Sales": df["Sales"].mean(),
        "Highest Sales": df["Sales"].max(),
        "Lowest Sales": df["Sales"].min(),
        "Total Quantity": df["Quantity"].sum(),
        "Best Selling Product": df.groupby("Product")["Sales"].sum().idxmax(),
        "Best Category": df.groupby("Category")["Sales"].sum().idxmax(),
        "Best Region": df.groupby("Region")["Sales"].sum().idxmax()
    }

    return report


# Generate report
final_report = sales_analysis_report(raw_df)

print("\n========== FINAL SALES ANALYSIS REPORT ==========")

for key, value in final_report.items():
    print(key, ":", value)


# STEP 34: UNIVERSAL DATASET LOADER

def load_dataset(file_path):

    if file_path.endswith(".csv"):
        df = pd.read_csv(file_path)

    elif file_path.endswith(".xlsx"):
        df = pd.read_excel(file_path)

    else:
        raise ValueError("Unsupported file format")

    return df


# Load our sales dataset
new_df = load_dataset("data/sales.csv")

print("\n========== UNIVERSAL DATA LOADER ==========")

print("Dataset Loaded Successfully!")

print("\nDataset Shape:", new_df.shape)

print("\nColumn Names:", new_df.columns.tolist())

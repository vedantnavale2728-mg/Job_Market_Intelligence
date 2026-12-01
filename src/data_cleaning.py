import pandas as pd

file_path = "data/indian-job-market-dataset.xlsx"
df = pd.read_excel(file_path)

print("Original dataset loaded successfully!")
print("Original rows:", df.shape[0])
print("Original columns:", df.shape[1])
print("Duplicate rows:", df.duplicated().sum())

df = df.drop_duplicates()

print("\n========== DUPLICATE REMOVAL ==========")
print("Rows after removing duplicates:", df.shape[0])
print("Duplicates remaining:", df.duplicated().sum())


#  Clean text columns
text_columns = [
    "title",
    "currency",
    "companyName",
    "tagsAndSkills",
    "salary",
    "location",
    "jobDescription",
    "experience"
]

for col in text_columns:
    df[col] = df[col].apply(
        lambda x: x.strip() if isinstance(x, str) else x
    )

# Convert blank text values into missing values
for col in text_columns:
    df[col] = df[col].replace("", pd.NA)

print("\n========== TEXT CLEANING ==========")
print("Text columns cleaned successfully!")

print("\nMissing values after text cleaning:")
print(df[text_columns].isnull().sum())


#  Clean salary values
df["minimumSalary"] = pd.to_numeric(
    df["minimumSalary"], errors="coerce"
)
df["maximumSalary"] = pd.to_numeric(
    df["maximumSalary"], errors="coerce"
)

# Treat zero salaries as undisclosed
df.loc[df["minimumSalary"] <= 0, "minimumSalary"] = pd.NA
df.loc[df["maximumSalary"] <= 0, "maximumSalary"] = pd.NA

print("\n========== SALARY CLEANING ==========")
print("Missing minimum salaries:", df["minimumSalary"].isna().sum())
print("Missing maximum salaries:", df["maximumSalary"].isna().sum())

# Check salary ranges that may need investigation
invalid_salary = (
    df["minimumSalary"].notna()
    & df["maximumSalary"].notna()
    & (df["minimumSalary"] > df["maximumSalary"])
)

print("Invalid salary ranges:", invalid_salary.sum())



#  Clean relative job posting dates
df["jobUploaded"] = df["jobUploaded"].astype("string").str.strip()

# Extract the number of days from values such as "6 Days Ago"
days_ago = df["jobUploaded"].str.extract(
    r"(?i)^(\d+)\s+days?\s+ago$",
    expand=False
)

df["daysAgo"] = pd.to_numeric(days_ago, errors="coerce")

print("\n========== DATE TEXT CLEANING ==========")
print("Rows with a recognized days-ago value:", df["daysAgo"].notna().sum())
print("Unrecognized or missing date values:", df["daysAgo"].isna().sum())
print("Sample values:")
print(df[["jobUploaded", "daysAgo"]].head(10))




#  Clean job posting date/status text
df["jobUploaded"] = df["jobUploaded"].astype("string").str.strip()

date_text = df["jobUploaded"].str.lower()

# Extract relative posting age where available
days_ago = date_text.str.extract(
    r"^(\d+)\s+days?\s+ago$",
    expand=False
)

df["daysAgo"] = pd.to_numeric(days_ago, errors="coerce")

# Standardize common recent-posting labels
df.loc[date_text == "today", "daysAgo"] = 0
df.loc[date_text == "just now", "daysAgo"] = 0
df.loc[date_text == "few hours ago", "daysAgo"] = 0

# Identify future or upcoming job postings
df["isUpcoming"] = date_text.str.startswith(
    "starts", na=False
)

print("\n========== DATE TEXT CLEANING ==========")
print("Rows with recognized posting age:", df["daysAgo"].notna().sum())
print("Upcoming postings:", df["isUpcoming"].sum())
print("Other unrecognized values:", df["daysAgo"].isna().sum())


#  Investigate unrecognized posting-date values
unrecognized_dates = df.loc[
    df["daysAgo"].isna(), "jobUploaded"
]

print("\n========== UNRECOGNIZED DATE VALUES ==========")
print("Most common values:")
print(unrecognized_dates.value_counts(dropna=False).head(20))


#  Save cleaned dataset
output_path = "data/cleaned_job_market.csv"
df.to_csv(output_path, index=False, encoding="utf-8-sig")

print("\n========== SAVE CLEANED DATA ==========")
print("Cleaned dataset saved to:", output_path)
print("Final rows:", df.shape[0])
print("Final columns:", df.shape[1])
print("Duplicate rows remaining:", df.duplicated().sum())


#  Verify the saved cleaned dataset
check_df = pd.read_csv("data/cleaned_job_market.csv")

print("\n========== SAVED FILE VERIFICATION ==========")
print("Saved rows:", check_df.shape[0])
print("Saved columns:", check_df.shape[1])
print("Duplicate rows:", check_df.duplicated().sum())
print("File loaded successfully:", not check_df.empty)
print("\nColumn names:")
print(check_df.columns.tolist())


#  Final missing-value analysis
print("\n========== FINAL MISSING-VALUE ANALYSIS ==========")

missing_count = check_df.isna().sum()
missing_percent = (missing_count / len(check_df) * 100).round(2)

missing_summary = pd.DataFrame({
    "Missing_Count": missing_count,
    "Missing_Percentage": missing_percent
})

print(missing_summary[missing_summary["Missing_Count"] > 0])


# Handle missing descriptive text
check_df["companyName"] = check_df["companyName"].fillna("Unknown")
check_df["tagsAndSkills"] = check_df["tagsAndSkills"].fillna("Not specified")

print("\n========== MISSING TEXT HANDLING ==========")
print("Missing company names:", check_df["companyName"].isna().sum())
print("Missing skills:", check_df["tagsAndSkills"].isna().sum())

# Save the updated cleaned dataset
check_df.to_csv(
    "data/cleaned_job_market.csv",
    index=False,
    encoding="utf-8-sig"
)

print("Updated cleaned dataset saved successfully!")


#  Final data-quality checks
final_df = pd.read_csv("data/cleaned_job_market.csv")

print("\n========== FINAL DATA QUALITY CHECK ==========")
print("Total rows:", len(final_df))
print("Total columns:", len(final_df.columns))
print("Duplicate rows:", final_df.duplicated().sum())

print("Missing company names:", final_df["companyName"].isna().sum())
print("Missing skills:", final_df["tagsAndSkills"].isna().sum())

print("Ratings below 0:", (final_df["AggregateRating"] < 0).sum())
print("Ratings above 5:", (final_df["AggregateRating"] > 5).sum())
print("Negative review counts:", (final_df["ReviewsCount"] < 0).sum())

invalid_experience = (
    final_df["minimumExperience"].notna()
    & final_df["maximumExperience"].notna()
    & (
        final_df["minimumExperience"]
        > final_df["maximumExperience"]
    )
)

print("Invalid experience ranges:", invalid_experience.sum())



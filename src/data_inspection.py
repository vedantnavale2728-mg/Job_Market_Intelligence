import pandas as pd

file_path = "data/indian-job-market-dataset.xlsx"

df = pd.read_excel(file_path)

print("========== DATASET INFORMATION ==========")

print("\nShape:")
print(df.shape)

print("\nData Types:")
print(df.dtypes)

print("\nMissing Values:")
print(df.isnull().sum())

print("\nDuplicate Rows:")
print(df.duplicated().sum())

print("\nBasic Statistics:")
print(df.describe(include="all"))

print("\n========== SALARY INSPECTION ==========")

print("\nCurrency Values:")
print(df["currency"].value_counts())

print("\nSalary Samples:")
print(df[["salary", "minimumSalary", "maximumSalary"]].head(20))

print("\nSalary Statistics:")
print(df[["minimumSalary", "maximumSalary"]].describe())

print("\nZero Salary Records:")
print((df["minimumSalary"] == 0).sum())
print((df["maximumSalary"] == 0).sum())

print("\n========== HIGH SALARY RECORDS ==========")

high_salary = df[df["maximumSalary"] > 5000000]

print(high_salary[
    ["title", "currency", "salary", "minimumSalary", "maximumSalary"]
].head(20))

print("\n========== EXTREME SALARY RECORDS ==========")

extreme_salary = df[df["maximumSalary"] >= 50000000]

print(extreme_salary[
    ["title", "currency", "salary", "minimumSalary", "maximumSalary"]
])
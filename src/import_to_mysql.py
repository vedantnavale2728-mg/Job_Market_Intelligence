    
from pathlib import Path
import getpass

import pandas as pd
import mysql.connector

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = PROJECT_ROOT / "data" / "cleaned_job_market.csv"

DB_NAME = "job_market_intelligence"
TABLE_NAME = "job_postings"
BATCH_SIZE = 500


def main():
    if not CSV_PATH.exists():
        print(f"CSV file not found: {CSV_PATH}")
        return

    print("Reading cleaned CSV...")
    df = pd.read_csv(CSV_PATH, low_memory=False)

    print(f"Rows: {len(df):,}")
    print(f"Columns: {len(df.columns)}")
    print("Column names:", df.columns.tolist())

    password = getpass.getpass("MySQL root password: ")

    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password=password,
        database=DB_NAME,
        port=3306
    )

    cursor = connection.cursor()
    table_created = False

    try:
        cursor.execute(
            "SHOW TABLES LIKE %s", (TABLE_NAME,)
        )

        if cursor.fetchone():
            print(
                f"Table {TABLE_NAME} already exists. "
                "Import cancelled to avoid duplicate data."
            )
            return

        # Create columns using safe, general text types first.
        # We'll optimize data types after inspecting the import.
        column_definitions = []

        for column in df.columns:
            safe_column = column.replace("`", "``")
            column_definitions.append(
                f"`{safe_column}` LONGTEXT"
            )

        create_sql = (
            f"CREATE TABLE `{TABLE_NAME}` ("
            + ", ".join(column_definitions)
            + ") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4"
        )

        cursor.execute(create_sql)
        table_created = True

        column_sql = ", ".join(
            f"`{column.replace('`', '``')}`"
            for column in df.columns
        )
        placeholders = ", ".join(
            ["%s"] * len(df.columns)
        )

        insert_sql = (
            f"INSERT INTO `{TABLE_NAME}` ({column_sql}) "
            f"VALUES ({placeholders})"
        )

        print("Importing rows in batches...")

        for start in range(0, len(df), BATCH_SIZE):
            batch = df.iloc[start:start + BATCH_SIZE]

            rows = [
                tuple(
                    None if pd.isna(value) else str(value)
                    for value in row
                )
                for row in batch.itertuples(
                    index=False, name=None
                )
            ]

            cursor.executemany(insert_sql, rows)
            connection.commit()

            print(
                f"Imported {min(start + BATCH_SIZE, len(df)):,}"
                f" / {len(df):,} rows"
            )

        print("\nImport completed successfully!")

    except Exception as error:
        connection.rollback()
        print(f"Import failed: {error}")

        if table_created:
            cursor.execute(
                f"DROP TABLE IF EXISTS `{TABLE_NAME}`"
            )
            connection.commit()
            print("Removed the incomplete import table.")

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    main()

import pandas as pd


def transform_data(df):

    print("\nStarting transformation...")

    # --------------------------------------------------
    # 1. Convert order_datetime to datetime
    # --------------------------------------------------

    df["order_datetime"] = pd.to_datetime(
        df["order_datetime"],
        errors="coerce"
    )

    # --------------------------------------------------
    # 2. Create date/time analysis columns
    # --------------------------------------------------

    df["order_date"] = df["order_datetime"].dt.date

    df["order_year"] = df["order_datetime"].dt.year

    df["order_month"] = df["order_datetime"].dt.month

    df["order_month_name"] = df["order_datetime"].dt.month_name()

    # --------------------------------------------------
    # 3. Clean categorical/text columns
    # --------------------------------------------------

    text_columns = [
        "channel",
        "payment_method",
        "order_status",
        "product_name",
        "category",
        "brand",
        "city",
        "state"
    ]

    for column in text_columns:
        df[column] = df[column].astype("string").str.strip()

    # Replace missing text values
    df[text_columns] = df[text_columns].fillna("Unknown")

    # --------------------------------------------------
    # 4. Convert numeric columns
    # --------------------------------------------------

    numeric_columns = [
        "quantity",
        "unit_price",
        "line_sales",
        "discount",
        "gst",
        "line_total"
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    # --------------------------------------------------
    # 5. Remove invalid records
    # --------------------------------------------------

    before_count = len(df)

    df = df.dropna(
        subset=[
            "order_id",
            "customer_id",
            "order_datetime",
            "line_total"
        ]
    )

    after_count = len(df)

    removed_records = before_count - after_count

    print("\nData quality check:")
    print("Rows before cleaning:", before_count)
    print("Rows after cleaning:", after_count)
    print("Invalid rows removed:", removed_records)

    # --------------------------------------------------
    # 6. Reset index
    # --------------------------------------------------

    df = df.reset_index(drop=True)

    # --------------------------------------------------
    # 7. Transformation completed
    # --------------------------------------------------

    print("\nTransformation completed!")

    return df
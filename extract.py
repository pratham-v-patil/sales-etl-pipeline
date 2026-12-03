import os

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

from transform import transform_data


# ==================================================
# 1. Load environment variables
# ==================================================

load_dotenv()


# ==================================================
# 2. MySQL connection
# ==================================================

mysql_user = os.getenv("MYSQL_USER")
mysql_password = os.getenv("MYSQL_PASSWORD")
mysql_host = os.getenv("MYSQL_HOST", "localhost")
mysql_port = os.getenv("MYSQL_PORT", "3306")
mysql_database = os.getenv("MYSQL_DATABASE", "ecommerce_analytics")

mysql_engine = create_engine(
    f"mysql+pymysql://{mysql_user}:{mysql_password}"
    f"@{mysql_host}:{mysql_port}/{mysql_database}"
)


# ==================================================
# 3. PostgreSQL connection
# ==================================================

postgres_user = os.getenv("POSTGRES_USER")
postgres_password = os.getenv("POSTGRES_PASSWORD")
postgres_host = os.getenv("POSTGRES_HOST", "localhost")
postgres_port = os.getenv("POSTGRES_PORT", "5432")
postgres_database = os.getenv("POSTGRES_DATABASE", "sales_analytics")

postgres_engine = create_engine(
    f"postgresql+psycopg2://{postgres_user}:{postgres_password}"
    f"@{postgres_host}:{postgres_port}/{postgres_database}"
)


# ==================================================
# 4. SQL query - Extract required sales data
# ==================================================

query = """
SELECT
    o.order_id,
    o.order_datetime,
    o.customer_id,

    oi.product_id,
    p.product_name,

    c.category_name AS category,
    b.brand_name AS brand,

    oi.qty AS quantity,
    oi.unit_price_taxable AS unit_price,

    oi.line_taxable AS line_sales,
    oi.discount_line AS discount,
    oi.gst_line_total AS gst,
    oi.line_total,

    o.channel,
    o.payment_method,
    o.order_status,

    ci.city_name AS city,
    s.state_name AS state

FROM orders o

JOIN order_items oi
    ON o.order_id = oi.order_id

JOIN products p
    ON oi.product_id = p.product_id

JOIN categories c
    ON p.category_id = c.category_id

JOIN brands b
    ON p.brand_id = b.brand_id

LEFT JOIN customer_addresses ca
    ON o.customer_id = ca.customer_id
    AND ca.is_default = 1

LEFT JOIN cities ci
    ON ca.city_id = ci.city_id

LEFT JOIN states s
    ON ci.state_code = s.state_code
"""


# ==================================================
# 5. Extract data from MySQL
# ==================================================

print("Starting data extraction...")

df = pd.read_sql(query, mysql_engine)

print("Data extracted successfully!")
print("Extracted rows:", len(df))


# ==================================================
# 6. Transform data using Pandas
# ==================================================

df = transform_data(df)


# ==================================================
# 7. Load data into PostgreSQL
# ==================================================

print("\nStarting PostgreSQL load...")


# Remove previous data before loading fresh data
with postgres_engine.begin() as connection:
    connection.execute(
        text("TRUNCATE TABLE sales_fact")
    )


# Load transformed data
df.to_sql(
    "sales_fact",
    postgres_engine,
    if_exists="append",
    index=False,
    chunksize=10000,
    method="multi"
)

print("Data loaded successfully into PostgreSQL!")


# ==================================================
# 8. Validate PostgreSQL data
# ==================================================

with postgres_engine.connect() as connection:

    result = connection.execute(
        text("SELECT COUNT(*) FROM sales_fact")
    )

    row_count = result.scalar()


print("\nPostgreSQL validation:")
print("Rows loaded:", row_count)


# ==================================================
# 9. Final ETL validation
# ==================================================

print("\nETL completed successfully!")

print("MySQL extracted rows:", len(df))
print("PostgreSQL loaded rows:", row_count)


# ==================================================
# 10. Row count validation
# ==================================================

if len(df) == row_count:
    print("Validation successful: Row counts match!")
else:
    print("WARNING: Row counts do not match!")
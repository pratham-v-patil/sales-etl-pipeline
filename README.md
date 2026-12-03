# E-Commerce Sales ETL Pipeline

## 1. Project Overview

This project implements an end-to-end ETL pipeline for e-commerce sales analytics.

The pipeline extracts transactional data from MySQL, performs data transformation and validation using Python and Pandas, loads the processed data into PostgreSQL, and uses TimescaleDB for time-series analysis.

### Current Architecture

```text
MySQL
   ↓
SQL Extraction
   ↓
Python / Pandas
   ↓
PostgreSQL
   ↓
TimescaleDB
   ↓
Airflow (Next Step)
   ↓
Power BI (Planned)
```

---

## 2. Source Database — MySQL

The source database is:

```text
Database: ecommerce_analytics
```

Relevant source tables include:

* orders
* order_items
* products
* categories
* brands
* customers
* customer_addresses
* cities
* states

### Source Data Validation

The main joins were validated before extraction.

| Validation                                 |         Result |
| ------------------------------------------ | -------------: |
| Orders + Order Items                       | 1,310,429 rows |
| Order Items + Products                     | 1,310,429 rows |
| Products + Categories                      |    29 products |
| Customer Addresses + Cities                |   400,225 rows |
| Cities + States                            |      34 cities |
| Final extraction                           | 1,310,429 rows |
| Missing products                           |              0 |
| Missing categories                         |              0 |
| Missing default-address locations          |              0 |
| Customers with exactly one default address |        200,000 |

These checks helped confirm that the required relationships were valid before running the ETL pipeline.

---

## 3. SQL Extraction

The extraction query combines order, product, category, brand, and location information.

The final dataset contains:

* Order information
* Customer information
* Product information
* Category
* Brand
* Quantity
* Unit price
* Sales amount
* Discount
* GST
* Line total
* Channel
* Payment method
* Order status
* City
* State

The extraction returned:

```text
1,310,429 rows
```

---

## 4. Python and Pandas Transformation

The transformation logic is implemented in `transform.py`.

### Transformations performed

* Converted `order_datetime` into a datetime data type
* Created `order_date`
* Created `order_year`
* Created `order_month`
* Created `order_month_name`
* Removed leading/trailing spaces from text fields
* Replaced missing text values with `Unknown`
* Converted numeric fields to numeric data types
* Checked for invalid records
* Reset the dataframe index

### Data Quality Result

```text
Rows before cleaning: 1,310,429
Rows after cleaning:  1,310,429
Invalid rows removed: 0
```

No records were removed during the transformation stage.

---

## 5. PostgreSQL Target Database

PostgreSQL was selected as the target analytics database.

```text
Database: sales_analytics
Table: sales_fact
```

The target table contains the transformed sales dataset.

### ETL Load Validation

The Python ETL process successfully loaded the transformed dataset into PostgreSQL.

```text
MySQL extracted rows:       1,310,429
PostgreSQL loaded rows:     1,310,429
```

The matching row counts confirmed that the complete extracted dataset was loaded successfully.

---

## 6. TimescaleDB

TimescaleDB was installed as a PostgreSQL extension to support time-series analysis.

### Implementation

The `sales_fact` table was converted into a TimescaleDB hypertable using:

```sql
SELECT create_hypertable(
    'sales_fact',
    by_range('order_datetime'),
    migrate_data => TRUE,
    if_not_exists => TRUE
);
```

The existing data was preserved during the conversion.

### Current Hypertable Status

```text
Table: sales_fact
Rows: 1,310,429
Chunks: 314
Time column: order_datetime
```

The sales data currently covers:

```text
Earliest order: 2020-02-21 07:13:20
Latest order:   2026-02-28 23:59:57
```

---

## 7. Time-Series Analysis

TimescaleDB's `time_bucket()` function was tested successfully.

Example:

```sql
SELECT
    time_bucket('1 month', order_datetime) AS month,
    COUNT(DISTINCT order_id) AS total_orders,
    SUM(line_total) AS total_sales
FROM sales_fact
GROUP BY month
ORDER BY month;
```

This groups individual transactions into monthly periods and calculates:

* Monthly order count
* Monthly sales

This confirms that the TimescaleDB time-series functionality is working correctly.

---

## 8. Airflow — Next Stage

Airflow will be used as the workflow orchestration layer.

The current ETL works successfully when executed through Python.

The next objective is to orchestrate the existing ETL using an Airflow DAG.

Planned workflow:

```text
Extract
   ↓
Transform
   ↓
Load
```

Airflow will control the execution order, scheduling, monitoring, and dependency management.

### Current Airflow Status

* WSL2 available
* Ubuntu 26.04 LTS available
* `shpan` sudo access verified
* Airflow installation not yet completed

Airflow implementation will be continued in the next development session.

---

## 9. Current Project Status

### Completed

* [x] MySQL source analysis
* [x] SQL joins and data validation
* [x] SQL extraction
* [x] Python/Pandas transformation
* [x] Data quality validation
* [x] PostgreSQL setup
* [x] PostgreSQL target table
* [x] Python to PostgreSQL ETL
* [x] Row-count validation
* [x] TimescaleDB installation
* [x] TimescaleDB extension
* [x] Hypertable conversion
* [x] Time-series aggregation using `time_bucket()`

### In Progress / Next

* [ ] Airflow installation
* [ ] Airflow DAG
* [ ] Orchestrate existing ETL
* [ ] Schedule the pipeline
* [ ] Final pipeline validation
* [ ] Power BI analytics layer

---

## 10. Technologies Used

* MySQL
* SQL
* Python
* Pandas
* SQLAlchemy
* PyMySQL
* PostgreSQL
* psycopg2
* TimescaleDB
* Airflow — next stage
* Power BI — planned analytics layer
* Git / GitHub

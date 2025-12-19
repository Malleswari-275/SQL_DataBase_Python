# 🚀 Simplified In‑Memory SQL Query Engine in Python

## 🎯 Project Overview

This project implements a **basic, in‑memory SQL query engine** from scratch using Python. 
The engine loads data from a CSV file into memory and allows you to run a limited subset of SQL (`SELECT`, `WHERE`, `COUNT`) through a command‑line interface (CLI). 

The goal is to demystify what happens inside a database when a simple query is executed by implementing a custom parser, executor, and CLI loop without using any external database libraries. 

---

## 📁 Repository Structure

All source code is organized into logical modules, along with sample CSV data files used for testing.  

SQL_DataBase_Python/
├── cli.py # Main entry point and CLI / REPL logic
├── engine.py # Core data loading and query execution (filter, projection, aggregation)
├── parser.py # SQL tokenizer and parser that builds internal query representation
├── exceptions.py # Custom exception classes for parser/execution errors
├── employees.csv # Sample CSV data file 1
├── products.csv # Sample CSV data file 2
└── README.md # Project documentation 


There is **no web server or port configuration** in this project; everything runs as a simple terminal application. 

---

## 💻 Setup and Running the CLI Application

### 1. Prerequisites

- **Python 3.x** installed on your system. 
- Only standard library modules are used:
  - `csv`
  - `re`
  - `os`  

No external dependencies or virtual environment are required for this project. 

---

### 2. Clone the Repository

git clone https://github.com/Malleswari-275/SQL_DataBase_Python.git
cd SQL_DataBase_Python

python cli.py

You will see a prompt sequence similar to:

Enter CSV file path: employees.csv
Loaded table: EMPLOYEES
SQL>

- At the `Enter CSV file path:` prompt, type the path to one of the CSV files (for example `employees.csv` or `products.csv`).  
- The table name is automatically derived from the file name (e.g., `employees.csv` → table `EMPLOYEES`).  

---

### 4. Exiting the Application

At the `SQL>` prompt, type:
exit or quit 
to terminate the program gracefully.  

---

## 🧠 Supported SQL Grammar (Critical Section)

This engine supports a **small, case‑insensitive subset of SQL**.   

### 1. Overall Query Form

Queries must follow this strict structure (square brackets indicate optional parts):

SELECT { * | column1, column2, ... | COUNT() | COUNT(column_name) }
FROM table_name
[ WHERE condition ]


- Keywords `SELECT`, `FROM`, `WHERE`, `COUNT` are case‑insensitive. 
- Table and column names are treated case‑insensitively by converting them internally to uppercase.

---

### 2. Tables and Columns

- **Table name** is derived from the CSV file name:
  - `employees.csv` → table `EMPLOYEES`
  - `products.csv` → table `PRODUCTS` 
- **Column names** come from the CSV header row and are stored internally in uppercase. 
  - Example: a column `Name` in the CSV is referred to as `NAME` internally, but the parser accepts any casing (`name`, `Name`, `NAME`). 

---

### 3. SELECT Clause (Projection)

Supported SELECT forms:  

1. **Select all columns**
---

### 2. Tables and Columns

- **Table name** is derived from the CSV file name:
  - `employees.csv` → table `EMPLOYEES`
  - `products.csv` → table `PRODUCTS` [page:2]  
- **Column names** come from the CSV header row and are stored internally in uppercase. 
  - Example: a column `Name` in the CSV is referred to as `NAME` internally, but the parser accepts any casing (`name`, `Name`, `NAME`). 

---

### 3. SELECT Clause (Projection)

Supported SELECT forms:   

1. **Select all columns**

SELECT * FROM EMPLOYEES;

- Returns all columns for all rows (or for rows matching the `WHERE` condition if present).   

2. **Select specific columns**

SELECT NAME, COUNTRY FROM EMPLOYEES;

- Column list: one or more column names separated by commas. 
- Unknown columns will trigger a parser or execution error via custom exceptions. 

3. **COUNT aggregate**

SELECT COUNT() FROM EMPLOYEES;
SELECT COUNT(SALARY) FROM EMPLOYEES;

- `COUNT()` returns the total row count after applying any `WHERE` filter. 
- `COUNT(column_name)` counts only rows where that column has a non‑empty/non‑null value in the filtered result set.  

> Note: Only **one** aggregate per query is supported and cannot be mixed with normal column projections (e.g., `SELECT NAME, COUNT()` is not supported). 

---

### 4. WHERE Clause (Filtering)

The engine supports a **single condition** in the WHERE clause with one comparison operator. 

#### 4.1 Condition Form

WHERE column_name OPERATOR value

Supported comparison operators:  

- `=`
- `!=`
- `>`
- `<`
- `>=`
- `<=`

#### 4.2 Data Type Rules

- **Numeric values**: no quotes.  
SELECT * FROM EMPLOYEES WHERE AGE > 30;
SELECT * FROM EMPLOYEES WHERE SALARY >= 70000;


- **String values**: must be enclosed in single quotes `'...'`.  
SELECT NAME, COUNTRY FROM EMPLOYEES WHERE COUNTRY = 'USA';
SELECT NAME FROM EMPLOYEES WHERE COUNTRY != 'INDIA';


There is **no support** for:

- `AND`, `OR`, or multiple conditions.  
- `LIKE`, `IN`, `BETWEEN`, `ORDER BY`, `GROUP BY`, `JOIN`, or subqueries.   

---

### 5. Error Handling

The project defines custom exceptions in `exceptions.py` to make error messages clear and user‑friendly. 

Typical error cases handled include:

- Invalid or unsupported SQL syntax.  
- Unknown table names.  
- Unknown column names in `SELECT` or `WHERE`.  
- Type mismatches (e.g., trying to compare a string column with a numeric literal without quotes). 

Errors are printed to the console without crashing the CLI, allowing the user to continue entering queries. 

---

## 🧪 Example Queries

Assume `employees.csv` has been loaded as table `EMPLOYEES`. 

1. **Select all data**

SELECT * FROM EMPLOYEES;


2. **Select specific columns**

SELECT NAME, COUNTRY FROM EMPLOYEES;


3. **Filter on numeric column**

SELECT * FROM EMPLOYEES WHERE SALARY >= 70000;

4. **Filter on string column**

SELECT NAME, AGE FROM EMPLOYEES WHERE COUNTRY != 'USA';

5. **Count rows with filter**

SELECT COUNT() FROM EMPLOYEES WHERE AGE < 30;

6. **Count non‑null values in a column**

SELECT COUNT(SALARY) FROM EMPLOYEES;

Similar queries can be run against `PRODUCTS` once `products.csv` is loaded. 

---

## 📊 Sample CSV Files

The repository includes at least two CSV files used during development and testing:   

- `employees.csv` – Employee‑style dataset (e.g., `NAME`, `AGE`, `COUNTRY`, `SALARY`, etc.).  
- `products.csv` – Product‑style dataset (e.g., product attributes).  

These files make it easy to validate the behavior of `SELECT`, `WHERE`, and `COUNT` queries across different schemas.  

---

## ✅ How This Meets the Task Requirements

- Public GitHub repository with all source code. 
- Clear **project overview** and purpose. 
- **Step‑by‑step instructions** to set up and run the CLI application (no ports/web server involved). 
- A **critical SQL grammar section** that precisely documents:
  - Query structure
  - Supported clauses
  - Operators
  - Examples  
- Python source code organized into `parser.py`, `engine.py`, `cli.py`, and `exceptions.py`. 
- At least two sample CSV files: `employees.csv` and `products.csv`.

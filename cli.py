# cli.py 

import os
from engine import load_data, execute_query
from parser import parse_query
from exceptions import SimpleSQLError, InvalidSyntaxError, ColumnNotFoundError

def print_results(results: list[dict]):
    """Prints the query results in a clean, tabular format."""
    if not results:
        print("\n--- Result: 0 rows ---\n")
        return

    # Get the column headers from the first dictionary
    headers = list(results[0].keys())
    
    # Determine column widths
    col_widths = {header: len(header) for header in headers}
    for row in results:
        for header in headers:
            col_widths[header] = max(col_widths[header], len(str(row.get(header, ''))))
            
    # Print Header
    header_line = " | ".join(f"{h.ljust(col_widths[h])}" for h in headers)
    print("\n" + "-" * len(header_line))
    print(header_line)
    print("-" * len(header_line))
    
    # Print Data
    for row in results:
        row_line = " | ".join(f"{str(row.get(h, '')).ljust(col_widths[h])}" for h in headers)
        print(row_line)
        
    print("-" * len(header_line))
    print(f"--- Result: {len(results)} rows ---\n")

def repl_loop():
    """The Read-Eval-Print Loop for the SQL engine."""
    print("🚀 Simple In-Memory SQL Engine")
    
    data_store = {}
    
    # --- Initial Data Load Loop ---
    while True:
        try:
            csv_path = input("Enter the path to your CSV file (e.g., employees.csv): ").strip()
            if not csv_path:
                print("Path cannot be empty.")
                continue

            print(f"Attempting to load data from: {csv_path}...")
            
            data, uppercase_fieldnames = load_data(csv_path) 
            
            # Use the filename (without extension) as the table name (UPPERCASE)
            base_name = os.path.basename(csv_path)
            table_name = os.path.splitext(base_name)[0].upper()
            
            data_store[table_name] = {
                'data': data,
                'columns': uppercase_fieldnames 
            }
            
            print(f"✅ Data loaded successfully! Table name: **{table_name}**")
            print(f"Available columns: {', '.join(data_store[table_name]['columns'])}")
            break
        except SimpleSQLError as e:
            print(f"🔴 Error: {e}")
        except Exception as e:
            print(f"🔴 An unexpected error occurred during file loading: {e}")

    # --- Main REPL Loop ---
    while True:
        try:
            query = input(f"\n{table_name} SQL> ").strip()
            
            if not query:
                continue
                
            if query.lower() in ('exit', 'quit'):
                print("Goodbye! 👋")
                break

            # 1. Parse
            parsed_query = parse_query(query)
            
            # 2. Execute
            results = execute_query(parsed_query, data_store)
            
            # 3. Print
            print_results(results)

        except (SimpleSQLError, InvalidSyntaxError, ColumnNotFoundError) as e:
            print(f"🔴 QUERY ERROR: {e}")
        except Exception as e:
            print(f"🔴 UNEXPECTED ERROR: {e}")
            
if __name__ == "__main__":
    repl_loop()
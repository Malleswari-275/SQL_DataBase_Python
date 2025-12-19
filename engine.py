# engine.py

import csv
from exceptions import SimpleSQLError, ColumnNotFoundError

# --- Data Loading ---

def load_data(file_path: str) -> tuple[list[dict], list[str]]:
    """
    Loads data from a CSV file and converts all column names to UPPERCASE.
    Returns: (list of data dictionaries, list of uppercase column names)
    """
    try:
        with open(file_path, 'r', newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            data = []
            
            original_fieldnames = reader.fieldnames
            if not original_fieldnames:
                raise SimpleSQLError(f"CSV file '{file_path}' has no header row.")
            
            uppercase_fieldnames = [name.upper() for name in original_fieldnames if name is not None]
            
            for row in reader:
                uppercase_row = {}
                for original_key, value in row.items():
                    if original_key is not None:
                        uppercase_row[original_key.upper()] = value
                data.append(uppercase_row)
                
        if not data:
            raise SimpleSQLError(f"CSV file '{file_path}' is empty or has no data rows.")
            
        return data, uppercase_fieldnames
    
    except FileNotFoundError:
        raise SimpleSQLError(f"Error: File not found at '{file_path}'")
    except Exception as e:
        raise SimpleSQLError(f"Error reading CSV: {e}")

# --- Execution Logic Helpers ---

def get_typed_value(value_str, target_type):
    """Converts a string value to the target type (int/float/str)."""
    try:
        if target_type == int:
            return int(value_str)
        if target_type == float:
            return float(value_str)
    except ValueError:
        pass 
    return value_str

def apply_where(rows: list[dict], where_clause: dict) -> list[dict]:
    """Filters the list of rows based on the WHERE clause condition."""
    if not where_clause:
        return rows 

    col = where_clause['column']
    op = where_clause['operator']
    val = where_clause['value']
    
    target_type = type(val)

    def evaluate_condition(row):
        row_val_str = row.get(col)
        
        # Check for null/empty/non-existent column
        if row_val_str is None or row_val_str.strip() == "":
            if op == '!=' and val is not None:
                return True
            return False 

        row_val = get_typed_value(row_val_str, target_type)

        # Comparison logic based on operator
        if op == '=':
            return row_val == val
        elif op == '!=':
            return row_val != val
        elif op == '>':
            return row_val > val
        elif op == '<':
            return row_val < val
        elif op == '>=':
            return row_val >= val
        elif op == '<=':
            return row_val <= val
        return False

    filtered_rows = [row for row in rows if evaluate_condition(row)]
    return filtered_rows

def apply_count(rows: list[dict], count_col: str) -> dict:
    """Applies the COUNT aggregation on the filtered rows."""
    if count_col == '*':
        count = len(rows)
    else:
        # Count non-null/non-empty values
        count = sum(1 for row in rows if row.get(count_col) and row.get(count_col).strip() != "")
    
    return {f"COUNT({count_col})": count}

def apply_select(rows: list[dict], select_cols: list[str], table_columns: list[str]) -> list[dict]:
    """Applies column projection to the filtered rows."""
    
    if select_cols == ['*']:
        return rows

    for col in select_cols:
        if col not in table_columns:
            raise ColumnNotFoundError(f"Selected column '{col}' does not exist.")

    projected_rows = []
    for row in rows:
        new_row = {col: row[col] for col in select_cols}
        projected_rows.append(new_row)
        
    return projected_rows

# --- Main Execution Function ---

def execute_query(parsed_query: dict, data_store: dict) -> list[dict]:
    """
    Main execution engine: processes the parsed query against the in-memory data.
    """
    table_name = parsed_query['table_name']
    
    if table_name not in data_store:
        raise SimpleSQLError(f"Table/file '{table_name}' is not loaded.")
        
    data_rows = data_store[table_name]['data']
    table_columns = data_store[table_name]['columns']
    
    # 1. Filter Rows (WHERE clause)
    if parsed_query['where_clause']:
        where_col = parsed_query['where_clause']['column']
        if where_col not in table_columns:
             raise ColumnNotFoundError(f"WHERE column '{where_col}' does not exist.")
             
        filtered_rows = apply_where(data_rows, parsed_query['where_clause'])
    else:
        filtered_rows = data_rows
        
    # 2. Aggregate (COUNT) or Project (SELECT)
    if parsed_query['is_aggregate']:
        count_col = parsed_query['select_cols'][0]
        if count_col != '*' and count_col not in table_columns:
             raise ColumnNotFoundError(f"COUNT column '{count_col}' does not exist.")
             
        # Returns a list containing one dictionary (the aggregate result)
        return [apply_count(filtered_rows, count_col)] 
    else:
        # Returns a list of projected dictionaries
        return apply_select(filtered_rows, parsed_query['select_cols'], table_columns)
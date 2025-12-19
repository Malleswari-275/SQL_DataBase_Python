# parser.py

import re
from exceptions import InvalidSyntaxError

def parse_where_clause(condition_str: str) -> dict:
    """
    Parses a single WHERE condition string into column, operator, and value.
    The value is automatically type-inferred (int, float, or string).
    """
    # Regex to find operators (=, !=, >=, <=, >, <)
    match = re.search(r'(!=|>=|<=|>|<|=)', condition_str)
    if not match:
        raise InvalidSyntaxError("WHERE clause requires a valid comparison operator.")

    operator = match.group(1).strip()
    parts = re.split(re.escape(operator), condition_str, maxsplit=1)
    
    if len(parts) != 2:
        raise InvalidSyntaxError("Invalid WHERE clause format.")
        
    column = parts[0].strip()
    value_raw = parts[1].strip()
    value = value_raw
    
    # Value Cleaning and Type Inference
    if (value_raw.startswith("'") and value_raw.endswith("'")) or \
       (value_raw.startswith('"') and value_raw.endswith('"')):
        # String value: remove quotes
        value = value_raw[1:-1]
    else:
        # Attempt to convert to number
        try:
            if '.' in value_raw:
                value = float(value_raw)
            else:
                value = int(value_raw)
        except ValueError:
            # Not a recognized string or number
            raise InvalidSyntaxError(f"Invalid value or missing quotes in WHERE clause: {value_raw}. Numeric values must be unquoted, strings must be quoted.")

    return {'column': column, 'operator': operator, 'value': value}

def parse_query(sql_query_string: str) -> dict:
    """
    Parses a simplified SQL query string into a structured dictionary.
    All column and table names are converted to UPPERCASE.
    """
    query = sql_query_string.strip().upper()

    # 1. Check for SELECT/FROM structure
    if not query.startswith("SELECT") or "FROM" not in query:
        raise InvalidSyntaxError("Query must start with SELECT and include FROM.")
    
    parts = re.split(r'\s+FROM\s+', query, maxsplit=1)

    select_clause = parts[0].replace("SELECT", "", 1).strip()
    remaining_query = parts[1].strip()

    # 2. Extract WHERE clause
    where_clause = None
    if "WHERE" in remaining_query:
        from_parts = re.split(r'\s+WHERE\s+', remaining_query, maxsplit=1)
        table_name = from_parts[0].strip()
        where_str = from_parts[1].strip()
        
        # Use the original (non-uppercase) query string for accurate quote handling
        # We re-process the WHERE part of the original query before uppercasing
        original_where_part_start = sql_query_string.upper().find("WHERE") + 5
        original_where_str = sql_query_string[original_where_part_start:].strip()
        
        where_clause = parse_where_clause(original_where_str)
        # Ensure the column name in the where clause is uppercase to match data keys
        if where_clause:
            where_clause['column'] = where_clause['column'].upper()

    else:
        table_name = remaining_query

    # 3. Extract SELECT columns and check for aggregation
    select_cols_raw = [col.strip() for col in select_clause.split(',')]
    select_cols = []
    is_aggregate = False

    for col in select_cols_raw:
        if col.startswith("COUNT("):
            if not col.endswith(")"):
                raise InvalidSyntaxError("COUNT function must be followed by closing parenthesis.")
            
            agg_col = col[6:-1].strip() 
            select_cols.append(agg_col if agg_col != '*' else '*')
            is_aggregate = True
            if len(select_cols_raw) > 1:
                 raise InvalidSyntaxError("COUNT() cannot be mixed with other selected columns.")
            break
        elif col: 
            select_cols.append(col)
    
    if is_aggregate and not select_cols:
         raise InvalidSyntaxError("COUNT function requires '*' or a column name inside.")

    if not is_aggregate and not select_cols:
        raise InvalidSyntaxError("SELECT clause must specify columns or *.")
        
    return {
        'select_cols': select_cols,
        'table_name': table_name,
        'where_clause': where_clause,
        'is_aggregate': is_aggregate
    }
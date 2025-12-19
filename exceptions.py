# exceptions.py

class SimpleSQLError(Exception):
    """Base exception for the SQL engine."""
    pass

class InvalidSyntaxError(SimpleSQLError):
    """Raised when the SQL query structure is invalid."""
    pass

class ColumnNotFoundError(SimpleSQLError):
    """Raised when a requested column does not exist in the data."""
    pass
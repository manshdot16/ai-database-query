import pyodbc
from config import DB_CONFIG

class DatabaseConnector:
    def __init__(self):
        self.connection_string = f"""
            DRIVER={{{DB_CONFIG['driver']}}};
            SERVER={DB_CONFIG['server']};
            DATABASE={DB_CONFIG['database']};
            UID={DB_CONFIG['username']};
            PWD={DB_CONFIG['password']};
        """
        
    def connect(self):
        try:
            self.conn = pyodbc.connect(self.connection_string)
            return True
        except Exception as e:
            print(f"Database connection error: {e}")
            return False
    
    def execute_query(self, query, params=None):
        try:
            cursor = self.conn.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            columns = [column[0] for column in cursor.description]
            
            rows = cursor.fetchall()
            
            return {"columns": columns, "data": rows, "error": None}
        except Exception as e:
            return {"error": str(e)}
    
    def get_table_names(self):
        try:
            cursor = self.conn.cursor()
            cursor.execute("SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_TYPE = 'BASE TABLE'")
            tables = [row[0] for row in cursor.fetchall()]
            return tables
        except Exception as e:
            print(f"Error fetching table names: {e}")
            return []
    
    def get_column_names(self, table_name):
        try:
            cursor = self.conn.cursor()
            cursor.execute(f"SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME = '{table_name}' ORDER BY ORDINAL_POSITION")
            columns = [row[0] for row in cursor.fetchall()]
            return columns
        except Exception as e:
            print(f"Error fetching column names for {table_name}: {e}")
            return []
    
    def close(self):
        if hasattr(self, 'conn'):
            self.conn.close()
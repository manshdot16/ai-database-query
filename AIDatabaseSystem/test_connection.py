import pyodbc
from config import DB_CONFIG

def test_connection():
    try:
        connection_string = f"""
            DRIVER={{{DB_CONFIG['driver']}}};
            SERVER={DB_CONFIG['server']};
            DATABASE={DB_CONFIG['database']};
            UID={DB_CONFIG['username']};
            PWD={DB_CONFIG['password']};
        """
        
        conn = pyodbc.connect(connection_string)
        print("Database connection successful!")
        
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sys.tables")
        tables = cursor.fetchall()
        
        print("Tables in database:")
        for table in tables:
            print(f" - {table[0]}")
            
        conn.close()
        return True
        
    except Exception as e:
        print(f"Database connection failed: {e}")
        return False

if __name__ == "__main__":
    test_connection()

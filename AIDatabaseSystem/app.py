from flask import Flask, render_template, request, jsonify
import pyodbc
from collections import OrderedDict
import json
from datetime import date, datetime

DB_CONFIG = {
    'server': 'LAPTOP-MU9QMLGA\\SQLEXPRESS',
    'database': 'AIDatabase',
    'username': 'sa',
    'password': '12345',
    'driver': 'ODBC Driver 17 for SQL Server'
}

app = Flask(__name__)
app.config['DEBUG'] = True
app.config['SECRET_KEY'] = 'ai-database-query-system-secret-key-2024'

def get_db_connection():
    """Create and return a database connection"""
    conn_str = f"DRIVER={DB_CONFIG['driver']};SERVER={DB_CONFIG['server']};DATABASE={DB_CONFIG['database']};UID={DB_CONFIG['username']};PWD={DB_CONFIG['password']}"
    return pyodbc.connect(conn_str)

class QueryProcessor:
    def __init__(self):
        pass

    def process_natural_language_query(self, query_text):
        """Process natural language queries and convert to SQL"""
        query_mapping = {
            "show all customers": "SELECT * FROM Customers",
            "show top 5 products": "SELECT TOP 5 * FROM Products",
            "show customers from mumbai": "SELECT * FROM Customers WHERE City = 'Mumbai'",
            "show top 10 customers from mumbai": "SELECT TOP 10 * FROM Customers WHERE City = 'Mumbai'",
            "सभी ग्राहक दिखाएं": "SELECT * FROM Customers",
            "मुंबई के ग्राहक दिखाएं": "SELECT * FROM Customers WHERE City = 'Mumbai'",
            "सर्व ग्राहक दाखवा": "SELECT * FROM Customers",
            "मुंबईचे ग्राहक दाखवा": "SELECT * FROM Customers WHERE City = 'Mumbai'"
        }
        
        sql_query = query_mapping.get(query_text.lower().strip(), query_text)
        return sql_query

def serialize_row(row, cursor):
    """Convert a pyodbc row to a JSON-serializable dictionary"""
    row_dict = OrderedDict()
    for index, column in enumerate(cursor.description):
        column_name = column[0]
        value = row[index]
        
        if isinstance(value, (datetime, date)):
            value = value.isoformat()
        elif isinstance(value, (bytes, bytearray)):
            value = value.decode('utf-8')
        elif value is None:
            value = None
            
        row_dict[column_name] = value
        
    return row_dict

@app.route('/')
def index():
    """Render the main query interface"""
    return render_template('index.html')

@app.route('/api/query', methods=['POST'])
def execute_query():
    """API endpoint to execute database queries"""
    try:
        query_text = request.json.get('query', '').strip()
        if not query_text:
            return jsonify({'error': 'No query provided'}), 400
        
        processor = QueryProcessor()
        sql_query = processor.process_natural_language_query(query_text)
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(sql_query)
        
        columns = [column[0] for column in cursor.description]
        
        rows = cursor.fetchall()
        serialized_data = [serialize_row(row, cursor) for row in rows]
        
        cursor.close()
        conn.close()
        
        return jsonify({
            'success': True,
            'query': sql_query,
            'columns': columns,
            'data': serialized_data,
            'count': len(serialized_data)
        })
        
    except pyodbc.Error as e:
        return jsonify({
            'success': False,
            'error': f'Database error: {str(e)}'
        }), 500
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Unexpected error: {str(e)}'
        }), 500

if __name__ == '__main__':
    app.run(debug=True)
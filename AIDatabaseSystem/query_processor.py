from flask import Flask, request, jsonify
import sqlite3  

class QueryProcessor:
    def __init__(self, db_path):
        self.db_path = db_path

    def process_natural_language_query(self, query_text):
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute(query_text)
            columns = [column[0] for column in cursor.description]
            rows = cursor.fetchall()
            
            data = [dict(zip(columns, row)) for row in rows]
            
            conn.close()
            return {'columns': columns, 'data': data}
        except Exception as e:
            return {'error': str(e)}

app = Flask(__name__)


db_path = 'your_database.db'  
query_processor = QueryProcessor(db_path)

@app.route('/api/query', methods=['POST'])
def query():
    query_text = request.json.get('query')
    if not query_text:
        return jsonify({'error': 'No query provided'}), 400
        
    result = query_processor.process_natural_language_query(query_text)
    return jsonify(result)

if __name__ == '__main__':
    app.run(debug=True)
import pandas as pd
import tempfile
import os

class ExcelProcessor:
    def __init__(self, db_connector):
        self.db = db_connector
        
    def process_excel_template(self, file_path):
        try:
            df = pd.read_excel(file_path)
            columns = df.columns.tolist()
            
            if not columns:
                return {"error": "No columns found in the template"}
            
            table_name = self.find_table_with_columns(columns)
            
            if not table_name:
                return {"error": "No matching table found for the provided columns"}
            
            column_list = ", ".join(columns)
            query = f"SELECT {column_list} FROM {table_name}"
            
            result = self.db.execute_query(query)
            return result
        except Exception as e:
            return {"error": str(e)}
    
    def find_table_with_columns(self, columns):
        tables = self.db.get_table_names()
        
        for table in tables:
            table_columns = self.db.get_column_names(table)
            if all(col in table_columns for col in columns):
                return table
        
        return None
    
    def export_to_excel(self, data, columns, filename="query_results.xlsx"):
        try:
            df = pd.DataFrame(data, columns=columns)
            temp_dir = tempfile.gettempdir()
            file_path = os.path.join(temp_dir, filename)
            df.to_excel(file_path, index=False)
            return file_path
        except Exception as e:
            print(f"Error exporting to Excel: {e}")
            return None
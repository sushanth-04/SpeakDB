"""
Multilingual Text-to-SQL Conversion System
Uses Gemini API to convert natural language queries to SQL
"""

import sqlite3
import google.generativeai as genai
from langdetect import detect
import sqlparse
from sqlparse.sql import IdentifierList, Identifier, Where
from sqlparse.tokens import Keyword, DML
import re
from typing import Dict, List, Tuple, Optional
import json

class MultilingualTextToSQL:
    def __init__(self, db_path: str, gemini_api_key: str):
        """
        Initialize the Text-to-SQL system
        
        Args:
            db_path: Path to SQLite database
            gemini_api_key: Gemini API key
        """
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.cursor = self.conn.cursor()
        
        # Configure Gemini
        genai.configure(api_key=gemini_api_key)
        self.model = genai.GenerativeModel('gemini-2.5-flash')
        
        # Language mapping
        self.language_names = {
            'en': 'English',
            'hi': 'Hindi',
            'te': 'Telugu',
            'es': 'Spanish',
            'fr': 'French',
            'de': 'German',
            'zh-cn': 'Chinese',
            'ja': 'Japanese',
            'ar': 'Arabic'
        }
    
    def detect_language(self, text: str) -> str:
        """Detect the language of input text"""
        try:
            lang_code = detect(text)
            return self.language_names.get(lang_code, lang_code)
        except:
            return "Unknown"
    
    def get_database_schema(self) -> str:
        """Extract database schema in readable format"""
        schema_info = []
        
        # Get all tables
        self.cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = self.cursor.fetchall()
        
        for table in tables:
            table_name = table[0]
            
            # Get columns for each table
            self.cursor.execute(f"PRAGMA table_info({table_name});")
            columns = self.cursor.fetchall()
            
            col_info = []
            for col in columns:
                col_name = col[1]
                col_type = col[2]
                col_info.append(f"{col_name} ({col_type})")
            
            schema_info.append(f"Table: {table_name}\nColumns: {', '.join(col_info)}")
        
        return "\n\n".join(schema_info)
    
    def validate_sql(self, sql_query: str) -> Tuple[bool, str]:
        """
        Validate SQL query for safety
        
        Returns:
            (is_valid, error_message)
        """
        try:
            # Parse SQL
            parsed = sqlparse.parse(sql_query)
            
            if not parsed:
                return False, "Could not parse SQL query"
            
            stmt = parsed[0]
            
            # Check if it's a SELECT statement
            first_token = stmt.token_first(skip_ws=True, skip_cm=True)
            if first_token.ttype is not DML or first_token.value.upper() != 'SELECT':
                return False, "Only SELECT queries are allowed"
            
            # Check for dangerous keywords
            dangerous_keywords = ['DROP', 'DELETE', 'UPDATE', 'INSERT', 'ALTER', 'CREATE', 'TRUNCATE']
            sql_upper = sql_query.upper()
            
            for keyword in dangerous_keywords:
                if keyword in sql_upper:
                    return False, f"Dangerous keyword '{keyword}' detected"
            
            # Ensure LIMIT clause exists (add if missing)
            if 'LIMIT' not in sql_upper:
                if not sql_query.rstrip().endswith(';'):
                    sql_query += ' LIMIT 100;'
                else:
                    sql_query = sql_query.rstrip(';') + ' LIMIT 100;'
            
            return True, sql_query
            
        except Exception as e:
            return False, f"Validation error: {str(e)}"
    
    def generate_sql(self, user_query: str, detected_lang: str) -> str:
        """
        Generate SQL query using Gemini API
        
        Args:
            user_query: Natural language query from user
            detected_lang: Detected language
            
        Returns:
            Generated SQL query
        """
        schema = self.get_database_schema()
        
        prompt = f"""You are an expert SQL assistant that converts natural language questions into valid SQLite3 queries.

Database Schema:
{schema}

User's Question (in {detected_lang}): {user_query}

Rules:
1. Generate ONLY valid SQLite3 SQL syntax
2. Use SELECT statements only
3. Always include a LIMIT clause (default 100) unless user specifies otherwise
4. Use proper JOIN syntax when querying multiple tables
5. Use SQLite date functions like strftime() for date operations
6. Return ONLY the SQL query without any explanation or markdown formatting
7. Do not include ```sql or ``` markers
8. Ensure the query is a single line or properly formatted

Generate the SQL query:"""

        try:
            response = self.model.generate_content(prompt)
            sql_query = response.text.strip()
            
            # Clean up the response
            sql_query = sql_query.replace('```sql', '').replace('```', '').strip()
            
            # Remove any explanatory text before or after the SQL
            lines = sql_query.split('\n')
            sql_lines = []
            for line in lines:
                line = line.strip()
                if line and (line.upper().startswith('SELECT') or 
                           line.upper().startswith('FROM') or
                           line.upper().startswith('WHERE') or
                           line.upper().startswith('GROUP') or
                           line.upper().startswith('ORDER') or
                           line.upper().startswith('LIMIT') or
                           line.upper().startswith('JOIN') or
                           line.upper().startswith('INNER') or
                           line.upper().startswith('LEFT') or
                           line.upper().startswith('AND') or
                           line.upper().startswith('ON') or
                           not line[0].isalpha()):
                    sql_lines.append(line)
            
            sql_query = ' '.join(sql_lines)
            
            return sql_query
            
        except Exception as e:
            raise Exception(f"Error generating SQL: {str(e)}")
    
    def execute_sql(self, sql_query: str) -> List[Tuple]:
        """
        Execute SQL query safely
        
        Returns:
            Query results as list of tuples
        """
        try:
            self.cursor.execute(sql_query)
            results = self.cursor.fetchall()
            
            # Get column names
            column_names = [description[0] for description in self.cursor.description]
            
            return column_names, results
            
        except sqlite3.Error as e:
            raise Exception(f"SQL execution error: {str(e)}")
    
    def generate_explanation(self, user_query: str, sql_query: str, 
                           results: List[Tuple], detected_lang: str) -> str:
        """Generate natural language explanation of results"""
        
        result_count = len(results)
        
        prompt = f"""Given the user's question and SQL results, provide a brief explanation in {detected_lang}.

User Question: {user_query}
SQL Query: {sql_query}
Number of Results: {result_count}

Provide a one-sentence explanation of what the results show. Keep it simple and natural.
Do not mention SQL or technical details."""

        try:
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except:
            return f"Query returned {result_count} result(s)."
    
    def process_query(self, user_query: str) -> Dict:
        """
        Main function to process user query end-to-end
        
        Returns:
            Dictionary containing results and metadata
        """
        result = {
            'success': False,
            'user_query': user_query,
            'detected_language': None,
            'generated_sql': None,
            'column_names': None,
            'results': None,
            'explanation': None,
            'error': None
        }
        
        try:
            # Step 1: Detect language
            detected_lang = self.detect_language(user_query)
            result['detected_language'] = detected_lang
            
            # Step 2: Generate SQL using Gemini
            sql_query = self.generate_sql(user_query, detected_lang)
            
            # Step 3: Validate SQL
            is_valid, validated_sql = self.validate_sql(sql_query)
            if not is_valid:
                result['error'] = validated_sql
                return result
            
            result['generated_sql'] = validated_sql
            
            # Step 4: Execute SQL
            column_names, query_results = self.execute_sql(validated_sql)
            result['column_names'] = column_names
            result['results'] = query_results
            
            # Step 5: Generate explanation
            explanation = self.generate_explanation(
                user_query, validated_sql, query_results, detected_lang
            )
            result['explanation'] = explanation
            
            result['success'] = True
            
        except Exception as e:
            result['error'] = str(e)
        
        return result
    
    def close(self):
        """Close database connection"""
        self.conn.close()


# Example usage and testing
def create_sample_database(db_path: str):
    """Create a sample database for testing"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create customers table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            country TEXT NOT NULL,
            email TEXT
        )
    ''')
    
    # Create orders table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY,
            customer_id INTEGER,
            product_name TEXT NOT NULL,
            amount REAL NOT NULL,
            order_date TEXT NOT NULL,
            FOREIGN KEY (customer_id) REFERENCES customers(id)
        )
    ''')
    
    # Insert sample data
    customers = [
        (1, 'Rahul Singh', 'India', 'rahul@example.com'),
        (2, 'Ananya Verma', 'India', 'ananya@example.com'),
        (3, 'John Doe', 'USA', 'john@example.com'),
        (4, 'Maria Garcia', 'Spain', 'maria@example.com'),
        (5, 'Li Wei', 'China', 'li@example.com')
    ]
    
    orders = [
        (1, 1, 'Laptop', 54000, '2024-01-15'),
        (2, 1, 'Mouse', 500, '2024-02-20'),
        (3, 2, 'Keyboard', 50500, '2024-01-10'),
        (4, 3, 'Monitor', 30000, '2024-03-05'),
        (5, 4, 'Headphones', 2000, '2024-01-25'),
        (6, 5, 'Webcam', 15000, '2024-02-14'),
        (7, 1, 'Desk', 8000, '2024-04-01'),
        (8, 2, 'Chair', 12000, '2024-03-18')
    ]
    
    cursor.executemany('INSERT OR IGNORE INTO customers VALUES (?, ?, ?, ?)', customers)
    cursor.executemany('INSERT OR IGNORE INTO orders VALUES (?, ?, ?, ?, ?)', orders)
    
    conn.commit()
    conn.close()


# Main execution
if __name__ == "__main__":
    # Setup
    db_path = "sales_database.db"
    gemini_api_key = "YOUR_GEMINI_API_KEY_HERE"  # Replace with your actual API key
    
    # Create sample database
    create_sample_database(db_path)
    
    # Initialize system
    text_to_sql = MultilingualTextToSQL(db_path, gemini_api_key)
    
    # Example queries in different languages
    test_queries = [
        "Show me top 5 customers by total sales in 2024",
        "मुझे 2024 के टॉप 5 कस्टमर्स दिखाओ जिनकी बिक्री सबसे ज़्यादा है",
        "2024లో అత్యధిక అమ్మకాలు చేసిన ఉత్పత్తులు చూపించు",
        "List all orders from India"
    ]
    
    # Process each query
    for query in test_queries:
        print(f"\n{'='*80}")
        print(f"Query: {query}")
        print(f"{'='*80}")
        
        result = text_to_sql.process_query(query)
        
        if result['success']:
            print(f"\nDetected Language: {result['detected_language']}")
            print(f"\nGenerated SQL:\n{result['generated_sql']}")
            print(f"\nResults ({len(result['results'])} rows):")
            print(f"Columns: {', '.join(result['column_names'])}")
            for row in result['results'][:10]:  # Show first 10 rows
                print(row)
            print(f"\nExplanation: {result['explanation']}")
        else:
            print(f"\nError: {result['error']}")
    
    # Cleanup
    text_to_sql.close()
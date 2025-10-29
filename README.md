# 🗣️ SpeakDB - Multilingual Text-to-SQL Conversion System

A powerful application that converts natural language queries in multiple languages into SQL queries using Google Gemini AI.

## ✨ Features

- 🌍 **Multilingual Support**: Query in English, Hindi, Telugu, Spanish, French, German, Chinese, Japanese, Arabic
- 🤖 **AI-Powered**: Uses Google Gemini for intelligent SQL generation
- 🔒 **Safe & Secure**: Automatic SQL validation, only SELECT queries allowed
- 📊 **Rich UI**: Beautiful Streamlit interface with query history
- 💾 **Flexible**: Works with sample database or custom SQLite databases
- 📥 **Export Results**: Download query results as CSV

## 🚀 Quick Start

### 1. Prerequisites

- Python 3.8 or higher
- Google Gemini API key ([Get one here](https://makersuite.google.com/app/apikey))

### 2. Installation

```bash
# Clone or download the project
git clone <repository-url>
cd speakdb

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure API Key (Secure Method)

**Important: Your API key will be stored securely in a .env file that should NEVER be committed to Git**

1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy your API key

5. Create a `.env` file in your project root:
```bash
# Copy the template
cp .env.example .env
```

6. Open `.env` and add your API key:
```bash
GEMINI_API_KEY=your_actual_api_key_here
```

**Security Note:** The `.env` file is already in `.gitignore` to prevent accidentally committing your API key to version control.

### 4. Run the Application

```bash
# Start Streamlit app
streamlit run streamlit_app.py
```

The app will open in your browser at `http://localhost:8501`

### 5. Using the System

1. **Ensure your .env file is configured** with your Gemini API key
2. **The app will automatically load your API key** from the .env file
3. **Choose database option**:
   - Use the sample database (recommended for testing)
   - Upload your own SQLite database
4. **Click "Initialize System"**
5. **Enter your query** in any supported language
6. **View results**, generated SQL, and explanations

## 📖 Example Queries

### English
```
Show me top 5 customers by total sales in 2024
List all orders from India
What are the total sales by country?
```

### Hindi (हिंदी)
```
मुझे 2024 के टॉप 5 कस्टमर्स दिखाओ
भारत के सभी ऑर्डर दिखाओ
2024 में सबसे ज्यादा बिक्री किस उत्पाद की हुई?
```

### Telugu (తెలుగు)
```
2024లో అత్యధిక అమ్మకాలు చేసిన ఉత్పత్తులు చూపించు
భారతదేశం నుండి అన్ని ఆర్డర్లు చూపించు
```

## 🏗️ Project Structure

```
multilingual-text-to-sql/
├── text_to_sql.py          # Core Text-to-SQL logic
├── streamlit_app.py        # Web interface
├── requirements.txt        # Python dependencies
├── .env                    # API key (create this, NOT in Git)
├── .env.example           # Template for .env file
├── .gitignore             # Git ignore rules
├── README.md              # This file
└── sales_database.db      # Sample database (auto-created)
```

## 🔧 Core Components

### 1. Language Detection
Uses `langdetect` to automatically identify the input language.

### 2. SQL Generation
- Extracts database schema
- Constructs intelligent prompts for Gemini
- Generates accurate SQLite-compatible queries

### 3. SQL Validation
- Ensures only SELECT queries are executed
- Blocks dangerous operations (DELETE, UPDATE, DROP)
- Automatically adds LIMIT clauses for safety

### 4. Query Execution
- Safe execution using SQLite3
- Proper error handling
- Result formatting and presentation

### 5. Result Explanation
- AI-generated explanations in the user's language
- Natural language summaries of results

## 🗄️ Sample Database Schema

The system creates a sample database with:

**customers** table:
- id (INTEGER)
- name (TEXT)
- country (TEXT)
- email (TEXT)

**orders** table:
- id (INTEGER)
- customer_id (INTEGER)
- product_name (TEXT)
- amount (REAL)
- order_date (TEXT)

## 🛠️ Using with Your Own Database

1. Prepare your SQLite database file
2. In the Streamlit app, select "Upload Custom Database"
3. Upload your `.db`, `.sqlite`, or `.sqlite3` file
4. Initialize the system
5. Start querying!

## 🎯 API Usage (Programmatic)

```python
from text_to_sql import MultilingualTextToSQL

# Initialize
system = MultilingualTextToSQL(
    db_path="your_database.db",
    gemini_api_key="your_api_key"
)

# Process a query
result = system.process_query("Show me all customers from India")

# Access results
if result['success']:
    print(f"SQL: {result['generated_sql']}")
    print(f"Results: {result['results']}")
    print(f"Explanation: {result['explanation']}")
else:
    print(f"Error: {result['error']}")

# Clean up
system.close()
```

## 🔒 Security Features

- **Environment Variables**: API key stored securely in .env file (not in code)
- **.gitignore Protection**: .env file is excluded from version control
- **SQL Injection Prevention**: Validates all generated SQL
- **Query Restrictions**: Only SELECT statements allowed
- **Result Limiting**: Automatic LIMIT clauses
- **Safe Execution**: Parameterized queries when possible

### 🔐 API Key Security Best Practices

1. **Never commit .env file** - It's in .gitignore by default
2. **Use .env.example** as a template for others
3. **Rotate API keys** regularly
4. **Limit API key permissions** in Google Cloud Console
5. **Don't share** your .env file with anyone

## 🌐 Supported Languages

- English (en)
- Hindi (hi)
- Telugu (te)
- Spanish (es)
- French (fr)
- German (de)
- Chinese (zh-cn)
- Japanese (ja)
- Arabic (ar)

## 📝 Notes

- The system works best with well-structured databases
- Complex queries may require multiple iterations
- Ensure your database has proper indexes for performance
- The free Gemini API has rate limits

## 🤝 Contributing

Contributions are welcome! Feel free to:
- Report bugs
- Suggest new features
- Improve documentation
- Add support for more languages

## 📄 License

This project is open source and available under the MIT License.

## 🙏 Acknowledgments

- Google Gemini for AI capabilities
- Streamlit for the beautiful UI framework
- SQLite for the robust database engine

## 📞 Support

For issues or questions:
1. Check the documentation
2. Review example queries
3. Ensure your API key is valid
4. Verify database schema compatibility

---

**Happy Querying! 🎉**
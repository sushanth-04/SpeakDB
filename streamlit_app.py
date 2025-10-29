"""
Streamlit Web Interface for Multilingual Text-to-SQL System
"""

import streamlit as st
import pandas as pd
import sqlite3
from text_to_sql import MultilingualTextToSQL, create_sample_database
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="Multilingual Text-to-SQL",
    page_icon="🗣️",
    layout="wide"
)

# Load API key from environment variable
def get_api_key():
    """Get API key from environment variable"""
    return os.getenv('GEMINI_API_KEY', '')

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sql-box {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
        font-family: monospace;
    }
    .success-box {
        background-color: #d4edda;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #28a745;
    }
    .error-box {
        background-color: #f8d7da;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #dc3545;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'initialized' not in st.session_state:
    st.session_state.initialized = False
    st.session_state.db_path = "sales_database.db"
    st.session_state.text_to_sql = None
    st.session_state.history = []

# Header
st.markdown('<h1 class="main-header">🗣️ Multilingual Text-to-SQL Converter</h1>', unsafe_allow_html=True)
st.markdown("### Query databases in natural language - supports multiple languages!")

# Sidebar for configuration
with st.sidebar:
    st.header("⚙️ Configuration")
    
    # Get API key from environment
    api_key = get_api_key()
    
    if api_key:
        st.success("✅ API key loaded from .env file")
        st.info("🔑 Using GEMINI_API_KEY from environment")
    else:
        st.error("❌ API key not found!")
        st.warning("Please add GEMINI_API_KEY to your .env file")
        st.code("GEMINI_API_KEY=your_api_key_here", language="bash")
    
    st.divider()
    
    db_option = st.radio(
        "Database Option",
        ["Use Sample Database", "Upload Custom Database"]
    )
    
    if db_option == "Upload Custom Database":
        uploaded_db = st.file_uploader("Upload SQLite Database", type=['db', 'sqlite', 'sqlite3'])
        if uploaded_db:
            with open("uploaded_db.db", "wb") as f:
                f.write(uploaded_db.read())
            st.session_state.db_path = "uploaded_db.db"
    
    if st.button("Initialize System", type="primary"):
        if not api_key:
            st.error("Please enter your Gemini API key!")
        else:
            with st.spinner("Initializing system..."):
                try:
                    # Create sample database if needed
                    if db_option == "Use Sample Database":
                        create_sample_database(st.session_state.db_path)
                    
                    # Initialize Text-to-SQL system
                    st.session_state.text_to_sql = MultilingualTextToSQL(
                        st.session_state.db_path,
                        api_key
                    )
                    st.session_state.initialized = True
                    st.success("✅ System initialized successfully!")
                except Exception as e:
                    st.error(f"❌ Initialization failed: {str(e)}")
    
    st.divider()
    
    # Display database schema
    if st.session_state.initialized:
        st.header("📊 Database Schema")
        try:
            schema = st.session_state.text_to_sql.get_database_schema()
            st.text(schema)
        except:
            st.info("Schema not available")
    
    st.divider()
    
    # Example queries
    st.header("💡 Example Queries")
    st.markdown("""
    **English:**
    - Show top 5 customers by sales
    - List all orders from 2024
    
    **Hindi:**
    - मुझे 2024 के सभी ऑर्डर दिखाओ
    
    **Telugu:**
    - 2024లో అమ్మకాలు చూపించు
    """)

# Main content area
if not st.session_state.initialized:
    st.info("👈 Please configure and initialize the system using the sidebar")
    
    # Show feature highlights
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("### 🌍 Multilingual Support")
        st.write("Query in English, Hindi, Telugu, Spanish, and more!")
    
    with col2:
        st.markdown("### 🤖 AI-Powered")
        st.write("Uses Google Gemini to understand natural language")
    
    with col3:
        st.markdown("### 🔒 Safe & Secure")
        st.write("Only SELECT queries allowed, with automatic validation")

else:
    # Query input
    st.header("🔍 Enter Your Query")
    
    col1, col2 = st.columns([4, 1])
    
    with col1:
        user_query = st.text_input(
            "Ask a question about your database in any language",
            placeholder="e.g., Show me all customers from India who ordered in 2024",
            label_visibility="collapsed"
        )
    
    with col2:
        execute_button = st.button("🚀 Execute", type="primary", use_container_width=True)
    
    # Process query
    if execute_button and user_query:
        with st.spinner("Processing your query..."):
            result = st.session_state.text_to_sql.process_query(user_query)
            
            # Add to history
            st.session_state.history.insert(0, result)
            
            # Display results
            if result['success']:
                # Language detection
                st.markdown(f"**Detected Language:** {result['detected_language']}")
                
                # Generated SQL
                st.markdown("### 📝 Generated SQL Query")
                st.markdown(f'<div class="sql-box">{result["generated_sql"]}</div>', unsafe_allow_html=True)
                
                # Results
                st.markdown("### 📊 Query Results")
                if result['results']:
                    df = pd.DataFrame(result['results'], columns=result['column_names'])
                    st.dataframe(df, use_container_width=True)
                    
                    # Download option
                    csv = df.to_csv(index=False)
                    st.download_button(
                        label="📥 Download Results as CSV",
                        data=csv,
                        file_name="query_results.csv",
                        mime="text/csv"
                    )
                    
                    # Row count
                    st.info(f"**Total Rows:** {len(result['results'])}")
                else:
                    st.warning("No results found")
                
                # Explanation
                if result['explanation']:
                    st.markdown("### 💬 Explanation")
                    st.markdown(f'<div class="success-box">{result["explanation"]}</div>', unsafe_allow_html=True)
            
            else:
                st.markdown("### ❌ Error")
                st.markdown(f'<div class="error-box">{result["error"]}</div>', unsafe_allow_html=True)
    
    # Query history
    if st.session_state.history:
        st.divider()
        st.header("📜 Query History")
        
        for idx, hist in enumerate(st.session_state.history[:5]):  # Show last 5 queries
            with st.expander(f"Query {idx + 1}: {hist['user_query'][:50]}..."):
                st.markdown(f"**Language:** {hist['detected_language']}")
                if hist['success']:
                    st.code(hist['generated_sql'], language='sql')
                    st.write(f"**Rows returned:** {len(hist['results'])}")
                else:
                    st.error(hist['error'])

# Footer
st.divider()
st.markdown("""
    <div style='text-align: center; color: #666;'>
        Built with ❤️ using Streamlit, Gemini AI, and SQLite
    </div>
""", unsafe_allow_html=True)
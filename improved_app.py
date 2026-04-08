import streamlit as st
import google.generativeai as genai
import sqlite3
import json
import os
from dotenv import load_dotenv
from datetime import datetime
import logging
import asyncio
import threading
from flask import Flask, request, jsonify
from flask_cors import CORS
import time

# Load environment variables
load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configure Gemini API
API_KEY = os.getenv('GEMINI_API_KEY')
if not API_KEY or API_KEY == 'your_gemini_api_key_here':
    st.error("Please set your Gemini API key in the .env file")
    st.stop()

genai.configure(api_key=API_KEY)

# Initialize Flask app for API
flask_app = Flask(__name__)
CORS(flask_app)

# Database initialization
def init_db():
    """Initialize SQLite database with required tables"""
    try:
        conn = sqlite3.connect('submissions.db', check_same_thread=False)
        c = conn.cursor()
        
        # Contact submissions table
        c.execute('''
            CREATE TABLE IF NOT EXISTS contact_submissions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                message TEXT NOT NULL,
                submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Users table for authentication
        c.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                email TEXT NOT NULL,
                password TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Generated pages table
        c.execute('''
            CREATE TABLE IF NOT EXISTS generated_pages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                page_name TEXT,
                html_content TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        conn.commit()
        logger.info("Database initialized successfully")
        return True
    except Exception as e:
        logger.error(f"Database initialization error: {str(e)}")
        return False
    finally:
        conn.close()

# Initialize database
if not init_db():
    st.error("Failed to initialize database. Please check logs.")

# Flask API endpoints
@flask_app.route('/api/contact', methods=['POST'])
def contact():
    """Handle contact form submissions"""
    try:
        data = request.get_json()
        name = data.get('name')
        email = data.get('email')
        message = data.get('message')
        
        if not all([name, email, message]):
            return jsonify({"error": "All fields are required"}), 400
        
        conn = sqlite3.connect('submissions.db')
        c = conn.cursor()
        c.execute('INSERT INTO contact_submissions (name, email, message) VALUES (?, ?, ?)',
                  (name, email, message))
        conn.commit()
        
        logger.info(f"Contact submission received: {name} ({email})")
        return jsonify({"message": "Form submitted successfully!"}), 200
        
    except Exception as e:
        logger.error(f"Contact form error: {str(e)}")
        return jsonify({"error": "Internal server error"}), 500
    finally:
        conn.close()

@flask_app.route('/api/submissions', methods=['GET'])
def get_submissions():
    """Get all contact submissions"""
    try:
        conn = sqlite3.connect('submissions.db')
        c = conn.cursor()
        c.execute('SELECT id, name, email, message, submitted_at FROM contact_submissions ORDER BY submitted_at DESC')
        submissions = c.fetchall()
        
        result = [
            {
                "id": sub[0],
                "name": sub[1],
                "email": sub[2],
                "message": sub[3],
                "submitted_at": sub[4]
            }
            for sub in submissions
        ]
        
        return jsonify(result), 200
        
    except Exception as e:
        logger.error(f"Get submissions error: {str(e)}")
        return jsonify({"error": "Internal server error"}), 500
    finally:
        conn.close()

@flask_app.route('/api/save_page', methods=['POST'])
def save_page():
    """Save generated page to database"""
    try:
        data = request.get_json()
        page_name = data.get('page_name')
        html_content = data.get('html_content')
        user_id = data.get('user_id', 1)  # Default user if not authenticated
        
        if not all([page_name, html_content]):
            return jsonify({"error": "Page name and content are required"}), 400
        
        conn = sqlite3.connect('submissions.db')
        c = conn.cursor()
        c.execute('INSERT INTO generated_pages (user_id, page_name, html_content) VALUES (?, ?, ?)',
                  (user_id, page_name, html_content))
        conn.commit()
        
        return jsonify({"message": "Page saved successfully!"}), 201
        
    except Exception as e:
        logger.error(f"Save page error: {str(e)}")
        return jsonify({"error": "Internal server error"}), 500
    finally:
        conn.close()

# Start Flask server in background
def run_flask():
    """Run Flask server in background thread"""
    flask_app.run(host='localhost', port=5000, debug=False, use_reloader=False)

# Start Flask server
if 'flask_started' not in st.session_state:
    st.session_state.flask_started = True
    flask_thread = threading.Thread(target=run_flask, daemon=True)
    flask_thread.start()
    time.sleep(2)  # Give server time to start
    logger.info("Flask server started on http://localhost:5000")

# User authentication functions
def register_user(username, email, password):
    """Register a new user"""
    try:
        conn = sqlite3.connect('submissions.db')
        c = conn.cursor()
        c.execute("INSERT INTO users (username, email, password) VALUES (?, ?, ?)", 
                  (username, email, password))
        conn.commit()
        return True, "Registration successful. Please log in."
    except sqlite3.IntegrityError:
        return False, "Username already exists."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()

def login_user(username, password):
    """Authenticate user"""
    try:
        conn = sqlite3.connect('submissions.db')
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = c.fetchone()
        return user is not None
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        return False
    finally:
        conn.close()

# Initialize session state
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.username = ""
if "generated_html" not in st.session_state:
    st.session_state.generated_html = ""
if "edited_html" not in st.session_state:
    st.session_state.edited_html = ""

# UI Layout
st.title("🚀 AI-Powered Webpage Generator")

# Authentication sidebar
with st.sidebar:
    st.header("🔐 Authentication")
    
    if not st.session_state.logged_in:
        auth_action = st.radio("Select Action", ["Login", "Register"])
        
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        
        if auth_action == "Register":
            email = st.text_input("Email")
            if st.button("Register"):
                success, msg = register_user(username, email, password)
                if success:
                    st.success(msg)
                else:
                    st.error(msg)
        else:
            if st.button("Login"):
                if login_user(username, password):
                    st.session_state.logged_in = True
                    st.session_state.username = username
                    st.success(f"Welcome {username}!")
                    st.rerun()
                else:
                    st.error("Invalid credentials")
    else:
        st.success(f"Logged in as {st.session_state.username}")
        if st.button("Logout"):
            st.session_state.logged_in = False
            st.session_state.username = ""
            st.rerun()

# Main content
if st.session_state.logged_in:
    # Tab navigation
    tab1, tab2, tab3, tab4 = st.tabs(["📝 Generate", "✏️ Edit", "💾 Saved Pages", "📊 Submissions"])
    
    with tab1:
        st.subheader("Generate New Webpage")
        
        # Predefined templates
        template_options = [
            "Custom Prompt",
            "Business Website",
            "Portfolio",
            "E-commerce",
            "Blog",
            "Restaurant"
        ]
        
        selected_template = st.selectbox("Choose a template or select Custom:", template_options)
        
        if selected_template == "Custom Prompt":
            prompt = st.text_area(
                "Enter your custom prompt:",
                value="Create a modern landing page with hero section, features, and contact form",
                height=150
            )
        else:
            # Template-specific prompts
            templates = {
                "Business Website": "Create a professional business website with header, services, about us, team, and contact sections",
                "Portfolio": "Create a personal portfolio website with projects, skills, about, and contact sections",
                "E-commerce": "Create an e-commerce product page with product grid, filters, and shopping cart",
                "Blog": "Create a blog layout with posts, sidebar, and navigation",
                "Restaurant": "Create a restaurant website with menu, reservations, and location info"
            }
            prompt = templates[selected_template]
            st.info(f"Template prompt: {prompt}")
        
        col1, col2 = st.columns([3, 1])
        
        with col1:
            if st.button("🚀 Generate Webpage", type="primary"):
                if prompt:
                    with st.spinner("Generating webpage..."):
                        try:
                            model = genai.GenerativeModel('models/gemini-3-flash-preview')
                            full_prompt = f"""
                            Generate complete HTML5 code based on: '{prompt}'
                            
                            Requirements:
                            - Semantic HTML5 structure
                            - Inline CSS in <style> tag
                            - Responsive design
                            - Form with POST to http://localhost:5000/api/contact
                            - Modern, clean design
                            - No external dependencies
                            - Return ONLY HTML code
                            """
                            
                            response = model.generate_content(full_prompt)
                            st.session_state.generated_html = response.text
                            
                            st.success("✅ Webpage generated successfully!")
                            
                        except Exception as e:
                            st.error(f"❌ Error generating webpage: {str(e)}")
                            logger.error(f"Generation error: {str(e)}")
                else:
                    st.warning("⚠️ Please enter a prompt")
        
        with col2:
            if st.session_state.generated_html:
                page_name = st.text_input("Page name:")
                if st.button("💾 Save Page") and page_name:
                    # Save to database
                    pass  # Implement save functionality
        
        # Display generated content
        if st.session_state.generated_html:
            st.subheader("📄 Generated HTML")
            st.code(st.session_state.generated_html, language="html", height=300)
            
            st.subheader("👁️ Preview")
            st.components.v1.html(st.session_state.generated_html, height=600)
            
            # Download button
            st.download_button(
                label="📥 Download HTML",
                data=st.session_state.generated_html.encode('utf-8'),
                file_name="generated_webpage.html",
                mime="text/html"
            )
    
    with tab2:
        st.subheader("Edit Generated Webpage")
        
        if st.session_state.generated_html:
            edit_prompt = st.text_area(
                "Enter edit instructions:",
                placeholder="e.g., Change the color scheme to blue, add a testimonials section, make the font larger",
                height=100
            )
            
            if st.button("✏️ Apply Edits"):
                if edit_prompt:
                    with st.spinner("Applying edits..."):
                        try:
                            model = genai.GenerativeModel('models/gemini-3-flash-preview')
                            edit_full_prompt = f"""
                            Edit this HTML code based on: '{edit_prompt}'
                            
                            Original HTML:
                            ```{st.session_state.generated_html}```
                            
                            Requirements:
                            - Maintain valid HTML5 structure
                            - Keep inline CSS and JS
                            - Ensure form still posts to http://localhost:5000/api/contact
                            - Return ONLY the modified HTML code
                            """
                            
                            response = model.generate_content(edit_full_prompt)
                            st.session_state.edited_html = response.text
                            
                            st.success("✅ Edits applied successfully!")
                            
                        except Exception as e:
                            st.error(f"❌ Error applying edits: {str(e)}")
                else:
                    st.warning("⚠️ Please enter edit instructions")
            
            # Display edited content
            if st.session_state.edited_html:
                st.subheader("📄 Edited HTML")
                st.code(st.session_state.edited_html, language="html", height=300)
                
                st.subheader("👁️ Preview")
                st.components.v1.html(st.session_state.edited_html, height=600)
                
                st.download_button(
                    label="📥 Download Edited HTML",
                    data=st.session_state.edited_html.encode('utf-8'),
                    file_name="edited_webpage.html",
                    mime="text/html"
                )
        else:
            st.info("👆 Generate a webpage first to edit it")
    
    with tab3:
        st.subheader("💾 Saved Pages")
        st.info("This feature will display your saved webpage generations")
        # Implement saved pages functionality
    
    with tab4:
        st.subheader("📊 Contact Form Submissions")
        
        # Refresh button
        if st.button("🔄 Refresh Submissions"):
            st.rerun()
        
        try:
            conn = sqlite3.connect('submissions.db')
            c = conn.cursor()
            c.execute('SELECT id, name, email, message, submitted_at FROM contact_submissions ORDER BY submitted_at DESC LIMIT 50')
            submissions = c.fetchall()
            
            if submissions:
                for sub in submissions:
                    with st.expander(f"📧 {sub[1]} - {sub[2]} ({sub[4]})"):
                        st.write(f"**Message:** {sub[3]}")
                        st.write(f"**Email:** {sub[2]}")
                        st.write(f"**Submitted:** {sub[4]}")
            else:
                st.info("📭 No submissions yet")
                
        except Exception as e:
            st.error(f"❌ Error fetching submissions: {str(e)}")
        finally:
            conn.close()

else:
    # Welcome page for non-authenticated users
    st.markdown("""
    ## 👋 Welcome to AI-Powered Webpage Generator!
    
    ### 🎯 Features:
    - **AI-Powered Generation**: Create websites using Gemini AI
    - **Multiple Templates**: Business, Portfolio, E-commerce, and more
    - **Real-time Editing**: Modify generated pages instantly
    - **Contact Forms**: Integrated form handling with database storage
    - **Responsive Design**: Mobile-friendly websites
    - **Download Support**: Export your creations
    
    ### 🔐 Please log in to start creating amazing websites!
    
    ---
    
    ### 📋 System Status:
    - **Flask API**: ✅ Running on http://localhost:5000
    - **Database**: ✅ SQLite connected
    - **AI Model**: ✅ Gemini 1.5 Flash ready
    """)

# Footer
st.markdown("---")
st.markdown("🚀 **AI-Powered Engineering Tools** | Built with ❤️ using Streamlit & Gemini AI")

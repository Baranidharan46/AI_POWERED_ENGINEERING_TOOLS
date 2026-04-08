# 🚀 AI-Powered Engineering Tools

An intelligent web application that generates and edits webpages using Google's Gemini AI. Built with Streamlit and Flask, this tool allows users to create professional websites through natural language prompts.

## ✨ Features

- 🤖 **AI-Powered Generation**: Create websites using natural language prompts
- � **Real-time Editing**: Modify generated pages instantly
- 🎨 **Multiple Templates**: Business, Portfolio, E-commerce, Blog, Restaurant
- 👤 **User Authentication**: Secure login/registration system
- 💾 **Database Storage**: SQLite backend for users and submissions
- 🔧 **REST API**: Flask server for form handling
- 📱 **Responsive Design**: Mobile-friendly generated websites
- ⬇️ **Export Support**: Download generated HTML files

## �️ Tech Stack

| Technology | Purpose |
|-------------|---------|
| **Streamlit** | Frontend UI framework |
| **Google Gemini AI** | AI content generation |
| **Flask** | REST API server |
| **SQLite** | Database management |
| **Python** | Backend logic |
| **HTML/CSS/JS** | Generated webpage content |

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Google Gemini API key ([Get one here](https://aistudio.google.com/app/apikey))

### Installation

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd AI-POWERED-ENGINEERING-TOOLS-main
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env and add your Gemini API key
   GEMINI_API_KEY=your_gemini_api_key_here
   ```

4. **Run the application**
   ```bash
   streamlit run improved_app.py
   ```

5. **Access the app**
   - Main Application: http://localhost:8501
   - API Server: http://localhost:5000

## 📁 Project Structure

```
├── improved_app.py          # Main application file
├── requirements.txt         # Python dependencies
├── .env                   # Environment variables (create this)
├── .gitignore            # Git ignore file
├── README.md              # This file
└── legacy/               # Old implementation files (ignore)
    ├── app.py
    ├── backend.py
    ├── final.py
    └── final_fixed.py
```

## 🎯 Usage Guide

### 1. **Authentication**
- Register a new account or login with existing credentials
- All features require authentication

### 2. **Generate Webpages**
- Choose from predefined templates or use custom prompts
- Available templates:
  - Business Website
  - Portfolio
  - E-commerce
  - Blog
  - Restaurant
- Click "Generate Webpage" to create AI-powered content

### 3. **Edit Webpages**
- Modify generated pages using natural language instructions
- Examples: "Change color scheme to blue", "Add testimonials section"
- Real-time preview of changes

### 4. **Export & Deploy**
- Download generated HTML files
- Deploy to any web server
- Forms automatically connect to your API

## 🔧 API Endpoints

The Flask server provides these endpoints:

- `POST /api/contact` - Handle contact form submissions
- `GET /api/submissions` - Retrieve all submissions
- `POST /api/save_page` - Save generated pages

## 📊 Database Schema

### Users Table
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username TEXT UNIQUE,
    email TEXT,
    password TEXT,
    created_at TIMESTAMP
);
```

### Contact Submissions Table
```sql
CREATE TABLE contact_submissions (
    id INTEGER PRIMARY KEY,
    name TEXT,
    email TEXT,
    message TEXT,
    submitted_at TIMESTAMP
);
```

### Generated Pages Table
```sql
CREATE TABLE generated_pages (
    id INTEGER PRIMARY KEY,
    user_id INTEGER,
    page_name TEXT,
    html_content TEXT,
    created_at TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id)
);
```

## ⚠️ Troubleshooting

### Common Issues

1. **API Key Error**
   ```
   Please set your Gemini API key in the .env file
   ```
   **Solution**: Add valid API key to `.env` file

2. **Rate Limit Error**
   ```
   You have reached a rate limit
   ```
   **Solution**: 
   - Wait for quota reset (daily)
   - Enable billing for higher limits
   - Monitor at https://ai.dev/rate-limit

3. **Module Not Found**
   ```
   ModuleNotFoundError: No module named 'xxx'
   ```
   **Solution**: Run `pip install -r requirements.txt`

4. **Port Already in Use**
   ```
   Address already in use
   ```
   **Solution**: Close conflicting applications or change ports

### Performance Tips
- Use Gemini 3 Flash model for faster responses
- Monitor API usage regularly
- Clear browser cache if UI issues occur

## 🔐 Security

- API keys stored in environment variables
- User authentication with password hashing (implement as needed)
- CORS enabled for cross-origin requests
- SQL injection prevention with parameterized queries

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 📞 Support

For issues and questions:
- Check the troubleshooting section above
- Verify API key and quota limits
- Review logs for specific error messages
- Create an issue in the repository

## 🚀 Future Enhancements

- [ ] User dashboard with project management
- [ ] More website templates
- [ ] Image generation integration
- [ ] Multi-language support
- [ ] Deployment automation
- [ ] Advanced AI editing features
- [ ] Collaboration features

---

**Built with ❤️ using Streamlit, Flask, and Google Gemini AI**

# QueryGenius AI – Intelligent Data Analytics Platform

An AI-powered data analytics platform that transforms business sales data into meaningful insights using natural language queries, SQL, and interactive visualizations.

## Overview

**QueryGenius AI** is an intelligent business analytics application built with Python and Streamlit. It enables users to explore sales data, monitor business performance, analyze trends, and generate insights through an interactive dashboard and an AI-powered assistant.

The platform integrates Google's Gemini AI with an SQLite database to help users ask business-related questions in natural language and obtain data-driven answers.

## Project Screenshots

### 1. Dashboard
![Dashboard](screenshots/dashboard.png)

### 2. Data Analytics
![Analytics](screenshots/analytics.png)

### 3. AI Data Assistant
![AI Assistant](screenshots/ai-assistant.png)

## Key Features

### 📊 Interactive Dashboard
- Real-time business performance overview.
- Key Performance Indicators (KPIs).
- Monthly sales performance visualization.
- Revenue analysis by category.
- Top-performing products and recent transactions.

### 🤖 AI Data Assistant
- Ask questions about business data using natural language.
- AI-powered SQL query generation.
- Execute database queries and retrieve insights.
- Understand business performance without manually writing SQL.

### 📈 Data Analytics
- Analyze sales trends and patterns.
- Explore revenue across different categories.
- Identify top-performing cities and products.
- Interactive charts and visualizations using Plotly.

### 📁 Data Upload & Management
- Upload and manage business datasets.
- Work with structured sales data.
- Store and retrieve records using SQLite.

### 📄 Reports & Export
- Generate business reports.
- Export analytical results.
- Create PDF reports using ReportLab.

### ⚙️ Settings
- Application configuration.
- AI integration settings.
- Database-related configuration.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| Data Analysis | Pandas, NumPy |
| Data Visualization | Plotly |
| Database | SQLite |
| AI Integration | Google Gemini API |
| File Processing | OpenPyXL |
| PDF Generation | ReportLab |
| Environment Management | Python-dotenv |
| Testing | Pytest |

## Project Structure

```text
QueryGenius-AI/
│
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
│
├── core/
│   └── ai_engine.py
│
├── database/
│   ├── db_manager.py
│   └── seed_data.py
│
├── ui/
│   └── pages/
│       ├── data_upload.py
│       ├── data_analytics.py
│       ├── data_management.py
│       ├── ai_assistant.py
│       ├── reports.py
│       └── settings.py
│
└── tests/
```

## Installation & Setup

Follow these steps to run QueryGenius AI locally.

### 1. Clone the Repository

```bash
git clone https://github.com/roshanshelke043-tech/QueryGenius-AI.git
```

### 2. Navigate to the Project Directory

```bash
cd QueryGenius-AI
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

## Configuration

The application uses the Google Gemini API for AI-powered data analysis.

### 1. Create the Environment File

Copy the example environment file:

```powershell
Copy-Item .env.example .env
```

### 2. Configure API Credentials

Open `.env` and add your Gemini API key:

```env
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
```

Replace the placeholder with your actual API key.

**Security Note:** Never upload your `.env` file or expose your API key on GitHub.

## Database Setup

The application uses SQLite for storing business sales transactions.

To initialize the database and generate sample sales records, run:

```bash
python -m database.seed_data
```

The database setup generates synthetic sales data for analytics and dashboard visualization.

## Run the Application

Start the Streamlit application:

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal. By default:

```text
http://localhost:8501
```

## Run Tests

Execute the automated test suite:

```bash
python -m pytest -v
```

**Project Test Status:** 47 tests passed successfully during development.

## Security

- API credentials are managed through environment variables.
- `.env` files are excluded from Git tracking.
- Virtual environments and Python cache files are excluded.
- Local SQLite database files are excluded from Git tracking.

## Future Enhancements

- Advanced predictive analytics.
- More AI-powered business insights.
- Additional data visualization options.
- Enhanced reporting capabilities.
- Cloud database integration.

## Developer

**Roshan Nitin Shelke**

GitHub: [@roshanshelke043-tech](https://github.com/roshanshelke043-tech)

Project Repository: [QueryGenius AI](https://github.com/roshanshelke043-tech/QueryGenius-AI)

---

*QueryGenius AI – Turning Business Data into Intelligent Decisions.*

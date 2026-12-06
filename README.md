# Solvyn ☀️
### Solar Plant Intelligence and Predictive Performance Analysis System

Solvyn is a machine-learning-based solar power plant analysis system designed to evaluate power generation performance, compare actual and predicted power output, and identify unusual deviations in solar plant performance.

The project combines machine learning, backend APIs, database integration, and a web-based dashboard to make solar plant performance analysis easier to understand.

## Key Features

- Solar power generation prediction using Random Forest models.
- Analysis of actual versus predicted power generation.
- Identification of abnormal deviations in power output.
- Separate analysis for Plant 1 and Plant 2.
- Interactive web dashboard for visualizing results.
- FastAPI backend for serving application data.
- PostgreSQL integration for structured data storage.

## Technologies Used

| Category | Technologies |
|---|---|
| Programming | Python, JavaScript |
| Machine Learning | Scikit-learn, Random Forest |
| Frontend | HTML, CSS, JavaScript |
| Backend | FastAPI |
| Database | PostgreSQL |
| API | REST API |
| Data Processing | Pandas, NumPy |

## Project Structure

```text
solvyn/
├── backend/
│   ├── main.py
│   ├── database.py
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── app.js
├── models/
│   ├── plant_1_rf.pkl
│   ├── plant_2_rf.pkl
│   └── project_config.pkl
├── results/
│   ├── plant_1_predictions.csv
│   ├── plant_1_anomalies.csv
│   ├── plant_2_predictions.csv
│   └── plant_2_anomalies.csv
├── .env.example
└── .gitignore
```

## Machine Learning Approach

The project uses Random Forest regression models to predict solar power generation for two solar plants.

The prediction results are compared with actual power generation values.

The system calculates prediction errors and uses deviation classifications to identify unusual performance.

The stored results include:
- Actual power output
- Predicted power output
- Residual error
- Absolute error
- Deviation classification

## Backend

The backend is developed using FastAPI and connects to PostgreSQL through SQLAlchemy and Psycopg.

It provides API endpoints for accessing plant information, prediction analysis, and deviation records.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/abhishekchalluri/solvyn.git
cd solvyn
```

### 2. Create a Python environment

```bash
python -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r backend/requirements.txt
```

### 4. Configure PostgreSQL

Create a PostgreSQL database named `solarsense`.

Create a `.env` file in the project root using `.env.example` as a template.

Configure your database connection:

```env
DATABASE_URL=postgresql+psycopg://username:password@localhost:5432/solarsense
```

**Database note:** The repository contains the database connection code but does not currently include a complete database schema or populated PostgreSQL backup. The database tables and records required by the API must be restored before database-dependent endpoints can work.

### 5. Run the backend

```bash
cd backend
uvicorn main:app --reload
```

API address: http://127.0.0.1:8000

Interactive API documentation: http://127.0.0.1:8000/docs

## Future Improvements

- Live solar power generation prediction.
- Real-time plant monitoring.
- Automated anomaly detection.
- Integration with live weather data.
- Improved analytics and reporting.
- Cloud deployment.

## Project Information

**Project Name:** Solvyn

**Domain:** Machine Learning | Renewable Energy | Data Analytics

**Developer:** Abhishek Challuri

**GitHub:** https://github.com/abhishekchalluri/solvyn

---

*Solvyn — Making Solar Plant Performance Smarter.*
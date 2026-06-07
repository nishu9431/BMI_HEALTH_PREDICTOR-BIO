# BMI and Health Risk Predictor

A full-stack Biology for Information Technology mini project built with Flask, MySQL, SQLAlchemy, Bootstrap 5, and Chart.js.

## Features

- User registration, login, logout, and password hashing
- Profile management
- BMI calculator with automatic category and health-risk prediction
- Dashboard with summary cards, charts, and health tips
- Reports page with search, date filters, delete, PDF export, and Excel export
- Dark mode and responsive health-themed UI
- MySQL database schema and sample data

## Tech Stack

- Frontend: HTML, CSS, JavaScript, Bootstrap 5
- Backend: Python Flask
- Database: MySQL
- ORM: SQLAlchemy
- Charts: Chart.js

## Project Structure

```text
BMI_Health_Predictor/
├── app.py
├── config.py
├── requirements.txt
├── README.md
├── project_report.md
├── database/
│   ├── schema.sql
│   └── sample_data.sql
├── static/
│   ├── css/
│   ├── js/
│   └── images/
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── bmi_calculator.html
│   ├── reports.html
│   └── profile.html
└── models/
```

## Installation

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Create the MySQL database and tables:

```sql
SOURCE database/schema.sql;
```

4. Optionally load demo data:

```sql
SOURCE database/sample_data.sql;
```

5. Configure environment variables for MySQL:

```bash
export SECRET_KEY='your-secret-key'
export MYSQL_HOST='localhost'
export MYSQL_PORT='3306'
export MYSQL_USER='root'
export MYSQL_PASSWORD='your-password'
export MYSQL_DB='bmi_health_predictor'
```

6. Run the app:

```bash
flask --app app run
```

## Notes

- If `DATABASE_URL` is set, the application will use it.
- If no MySQL values are set, the app falls back to a local SQLite database for quick testing.
- BMI thresholds follow standard WHO-style categories:
  - Underweight: below 18.5
  - Normal: 18.5 to 24.9
  - Overweight: 25.0 to 29.9
  - Obese: 30 and above

## Demo Account

If you load the sample data, use:

- Email: `demo@example.com`
- Password: `Demo@123`

## Deliverables

- Complete source code
- MySQL schema
- Flask backend APIs
- Responsive frontend
- Sample data
- README guide
- Project report documentation

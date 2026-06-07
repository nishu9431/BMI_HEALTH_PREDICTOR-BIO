# Project Report

## Title
BMI and Health Risk Predictor

## Objective
To build a responsive full-stack application that calculates BMI, predicts health risk, suggests diet plans, and stores user history for reporting and analysis.

## Modules Implemented

### Authentication Module
- User registration
- User login
- Password hashing
- Profile management
- Logout

### BMI Calculator Module
- Accepts name, age, gender, height, and weight
- Calculates BMI automatically
- Classifies BMI category
- Predicts health risk level
- Shows diet recommendations

### Dashboard Module
- Displays total BMI records
- Shows latest BMI result
- Includes chart visualizations
- Provides health tips and reminders

### Reports Module
- Search records
- Filter by date range
- Delete records
- Export to PDF
- Export to Excel

### Analytics Module
- Monthly BMI trends
- BMI category distribution
- Health risk statistics
- Weight progress chart support

## Database Design

### users
- id
- fullname
- email
- password
- created_at

### bmi_records
- id
- user_id
- age
- gender
- height
- weight
- bmi
- bmi_category
- health_risk
- diet_plan
- created_at

## BMI Logic

BMI = Weight (kg) / Height² (m²)

Categories used in the application:
- Underweight: below 18.5
- Normal: 18.5 to 24.9
- Overweight: 25.0 to 29.9
- Obese: 30 and above

## Health Risk Mapping
- Underweight: moderate risk, malnutrition concerns
- Normal: low risk
- Overweight: moderate risk, diabetes and heart disease warnings
- Obese: high risk, hypertension and cardiovascular risk

## UI Design
- Bootstrap 5 responsive layout
- Health-themed color palette
- Dark mode toggle
- Card-based dashboard
- Mobile-friendly forms and charts

## Conclusion
This project demonstrates how web technologies and database-driven logic can be used to create a practical BMI health monitoring system for educational use.

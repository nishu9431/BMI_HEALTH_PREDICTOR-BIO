from __future__ import annotations

import csv
import io
from collections import Counter, defaultdict
from datetime import date, datetime, time
from decimal import Decimal

from flask import Flask, abort, flash, jsonify, redirect, render_template, request, send_file, url_for
from flask_login import current_user, login_required, login_user, logout_user
from sqlalchemy import or_
from openpyxl import Workbook
from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from werkzeug.exceptions import RequestEntityTooLarge

from config import Config
from models import db, login_manager
from models.bmi_record import BMIRecord
from models.user import User


app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)
login_manager.init_app(app)


@app.template_filter("currency")
def currency_filter(value: float | int | Decimal) -> str:
    return f"{value:,.2f}"


@app.template_filter("format_date")
def format_date_filter(value: datetime | None) -> str:
    if not value:
        return "-"
    return value.strftime("%d %b %Y, %I:%M %p")


def bmi_category(bmi: float) -> str:
    if bmi < 18.5:
        return "Underweight"
    if bmi < 25:
        return "Normal"
    if bmi < 30:
        return "Overweight"
    return "Obese"


def health_details(category: str) -> dict[str, str]:
    mapping = {
        "Underweight": {
            "risk": "Moderate Risk",
            "risk_class": "warning",
            "color": "#f59e0b",
            "diet_plan": "High-protein foods, milk, eggs, nuts, bananas",
            "tips": "Increase calorie intake with nutrient-dense meals and strength-based exercise.",
        },
        "Normal": {
            "risk": "Low Risk",
            "risk_class": "success",
            "color": "#16a34a",
            "diet_plan": "Balanced diet, fruits, vegetables, whole grains",
            "tips": "Maintain a balanced diet, regular activity, and consistent hydration.",
        },
        "Overweight": {
            "risk": "Moderate Risk",
            "risk_class": "warning",
            "color": "#f59e0b",
            "diet_plan": "Low-calorie foods, salads, green vegetables, oats",
            "tips": "Focus on calorie control, portion sizes, and daily walking or cardio.",
        },
        "Obese": {
            "risk": "High Risk",
            "risk_class": "danger",
            "color": "#dc2626",
            "diet_plan": "Low-fat diet, fiber-rich foods, avoid sugary drinks, daily exercise",
            "tips": "Seek structured nutrition support, increase movement, and reduce processed sugar.",
        },
    }
    return mapping[category]


def calculate_bmi(weight_kg: float, height_cm: float) -> float:
    height_m = height_cm / 100.0
    if height_m <= 0:
        raise ValueError("Height must be greater than zero.")
    return round(weight_kg / (height_m * height_m), 2)


def parse_float(value: str | None) -> float:
    if value is None or value.strip() == "":
        raise ValueError("Missing numeric value.")
    return float(value)


def parse_int(value: str | None) -> int:
    if value is None or value.strip() == "":
        raise ValueError("Missing integer value.")
    return int(value)


@app.context_processor
def inject_globals() -> dict[str, object]:
    return {
        "current_year": datetime.utcnow().year,
    }


@app.route("/")
def index():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        fullname = request.form.get("fullname", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not fullname or not email or not password:
            flash("Please fill in all required fields.", "danger")
        elif password != confirm_password:
            flash("Passwords do not match.", "danger")
        elif User.query.filter_by(email=email).first():
            flash("An account with this email already exists.", "warning")
        else:
            user = User(fullname=fullname, email=email)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            flash("Registration successful. Please log in.", "success")
            return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            login_user(user)
            flash("Welcome back.", "success")
            next_page = request.args.get("next")
            return redirect(next_page or url_for("dashboard"))
        flash("Invalid email or password.", "danger")

    return render_template("login.html")


@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    records = (
        BMIRecord.query.filter_by(user_id=current_user.id)
        .order_by(BMIRecord.created_at.desc())
        .all()
    )
    latest_record = records[0] if records else None
    total_records = len(records)
    category_counter = Counter(record.bmi_category for record in records)
    risk_counter = Counter(record.health_risk for record in records)
    monthly_values = defaultdict(list)
    weight_points = []

    for record in reversed(records):
        month_key = record.created_at.strftime("%b %Y")
        monthly_values[month_key].append(record.bmi)
        weight_points.append(
            {
                "label": record.created_at.strftime("%d %b"),
                "weight": record.weight,
            }
        )

    monthly_labels = list(monthly_values.keys())
    monthly_bmi = [round(sum(values) / len(values), 2) for values in monthly_values.values()]

    summary_cards = [
        {"label": "Underweight", "value": category_counter.get("Underweight", 0), "color": "warning"},
        {"label": "Normal", "value": category_counter.get("Normal", 0), "color": "success"},
        {"label": "Overweight", "value": category_counter.get("Overweight", 0), "color": "warning"},
        {"label": "Obese", "value": category_counter.get("Obese", 0), "color": "danger"},
    ]

    tips = [
        "Drink at least 8 glasses of water daily.",
        "Aim for 30 minutes of physical activity each day.",
        "Keep a consistent sleep schedule.",
    ]

    return render_template(
        "dashboard.html",
        records=records[:5],
        latest_record=latest_record,
        total_records=total_records,
        category_counter=category_counter,
        risk_counter=risk_counter,
        summary_cards=summary_cards,
        monthly_labels=monthly_labels,
        monthly_bmi=monthly_bmi,
        weight_points=weight_points[-12:],
        tips=tips,
    )


@app.route("/bmi-calculator", methods=["GET", "POST"])
@login_required
def bmi_calculator():
    result = None
    if request.method == "POST":
        try:
            fullname = request.form.get("fullname", "").strip()
            age = parse_int(request.form.get("age"))
            gender = request.form.get("gender", "").strip()
            height = parse_float(request.form.get("height"))
            weight = parse_float(request.form.get("weight"))

            if not fullname or not gender:
                raise ValueError("Name and gender are required.")

            bmi_value = calculate_bmi(weight, height)
            category = bmi_category(bmi_value)
            details = health_details(category)
            record = BMIRecord(
                user_id=current_user.id,
                age=age,
                gender=gender,
                height=height,
                weight=weight,
                bmi=bmi_value,
                bmi_category=category,
                health_risk=details["risk"],
                diet_plan=details["diet_plan"],
            )
            db.session.add(record)
            db.session.commit()
            result = {
                "fullname": fullname,
                "age": age,
                "gender": gender,
                "height": height,
                "weight": weight,
                "bmi": bmi_value,
                "category": category,
                "details": details,
                "diet_plan": details["diet_plan"],
            }
            flash("BMI record saved successfully.", "success")
        except (ValueError, TypeError) as exc:
            flash(str(exc), "danger")

    return render_template("bmi_calculator.html", result=result)


@app.route("/reports")
@login_required
def reports():
    query_text = request.args.get("q", "").strip()
    start_date = request.args.get("start_date", "").strip()
    end_date = request.args.get("end_date", "").strip()

    query = BMIRecord.query.filter_by(user_id=current_user.id)
    if query_text:
        query = query.filter(
            or_(
                BMIRecord.bmi_category.ilike(f"%{query_text}%"),
                BMIRecord.health_risk.ilike(f"%{query_text}%"),
                BMIRecord.gender.ilike(f"%{query_text}%"),
            )
        )
    if start_date:
        query = query.filter(BMIRecord.created_at >= datetime.fromisoformat(start_date))
    if end_date:
        end_datetime = datetime.combine(date.fromisoformat(end_date), time.max)
        query = query.filter(BMIRecord.created_at <= end_datetime)

    records = query.order_by(BMIRecord.created_at.desc()).all()

    return render_template(
        "reports.html",
        records=records,
        query_text=query_text,
        start_date=start_date,
        end_date=end_date,
        total_records=len(records),
        category_counts=Counter(record.bmi_category for record in records),
        risk_counts=Counter(record.health_risk for record in records),
    )


@app.route("/reports/delete/<int:record_id>", methods=["POST"])
@login_required
def delete_record(record_id: int):
    record = BMIRecord.query.filter_by(id=record_id, user_id=current_user.id).first_or_404()
    db.session.delete(record)
    db.session.commit()
    flash("Record deleted successfully.", "info")
    return redirect(url_for("reports"))


@app.route("/reports/export/pdf")
@login_required
def export_pdf():
    records = (
        BMIRecord.query.filter_by(user_id=current_user.id)
        .order_by(BMIRecord.created_at.desc())
        .all()
    )

    buffer = io.BytesIO()
    document = SimpleDocTemplate(
        buffer,
        pagesize=landscape(letter),
        rightMargin=24,
        leftMargin=24,
        topMargin=24,
        bottomMargin=24,
    )
    styles = getSampleStyleSheet()
    title_style = styles["Title"]
    title_style.textColor = colors.HexColor("#0f766e")
    normal_style = ParagraphStyle(
        "ReportNote",
        parent=styles["BodyText"],
        fontSize=9,
        leading=11,
    )

    elements = [
        Paragraph("BMI and Health Risk Report", title_style),
        Spacer(1, 0.15 * inch),
        Paragraph(f"Generated for {current_user.fullname} on {datetime.utcnow().strftime('%d %b %Y')}", normal_style),
        Spacer(1, 0.15 * inch),
    ]

    table_data = [["Date", "Age", "Gender", "Height", "Weight", "BMI", "Category", "Risk"]]
    for record in records:
        table_data.append([
            record.created_at.strftime("%d %b %Y"),
            str(record.age),
            record.gender,
            f"{record.height:.1f} cm",
            f"{record.weight:.1f} kg",
            f"{record.bmi:.2f}",
            record.bmi_category,
            record.health_risk,
        ])

    table = Table(table_data, repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f766e")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#94a3b8")),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.whitesmoke, colors.HexColor("#ecfeff")]),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
            ]
        )
    )
    elements.append(table)
    document.build(elements)
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name="bmi_health_report.pdf", mimetype="application/pdf")


@app.route("/reports/export/excel")
@login_required
def export_excel():
    records = (
        BMIRecord.query.filter_by(user_id=current_user.id)
        .order_by(BMIRecord.created_at.desc())
        .all()
    )
    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = "BMI Records"
    worksheet.append(["Date", "Age", "Gender", "Height (cm)", "Weight (kg)", "BMI", "Category", "Risk", "Diet Plan"])
    for record in records:
        worksheet.append([
            record.created_at.strftime("%d %b %Y"),
            record.age,
            record.gender,
            record.height,
            record.weight,
            record.bmi,
            record.bmi_category,
            record.health_risk,
            record.diet_plan,
        ])

    for column_cells in worksheet.columns:
        max_length = max(len(str(cell.value or "")) for cell in column_cells)
        worksheet.column_dimensions[column_cells[0].column_letter].width = min(max_length + 2, 32)

    buffer = io.BytesIO()
    workbook.save(buffer)
    buffer.seek(0)
    return send_file(
        buffer,
        as_attachment=True,
        download_name="bmi_health_report.xlsx",
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    if request.method == "POST":
        fullname = request.form.get("fullname", "").strip()
        email = request.form.get("email", "").strip().lower()
        current_password = request.form.get("current_password", "")
        new_password = request.form.get("new_password", "")

        if not fullname or not email:
            flash("Name and email are required.", "danger")
        elif User.query.filter(User.email == email, User.id != current_user.id).first():
            flash("Another account already uses this email.", "warning")
        else:
            current_user.fullname = fullname
            current_user.email = email
            if current_password or new_password:
                if not current_user.check_password(current_password):
                    flash("Current password is incorrect.", "danger")
                    return redirect(url_for("profile"))
                if len(new_password) < 6:
                    flash("New password must be at least 6 characters.", "warning")
                    return redirect(url_for("profile"))
                current_user.set_password(new_password)
            db.session.commit()
            flash("Profile updated successfully.", "success")
            return redirect(url_for("profile"))

    records_count = BMIRecord.query.filter_by(user_id=current_user.id).count()
    latest_record = (
        BMIRecord.query.filter_by(user_id=current_user.id).order_by(BMIRecord.created_at.desc()).first()
    )
    return render_template("profile.html", records_count=records_count, latest_record=latest_record)


@app.route("/api/dashboard")
@login_required
def api_dashboard():
    records = BMIRecord.query.filter_by(user_id=current_user.id).order_by(BMIRecord.created_at.asc()).all()
    return jsonify(
        {
            "total_records": len(records),
            "categories": Counter(record.bmi_category for record in records),
            "risks": Counter(record.health_risk for record in records),
            "history": [
                {
                    "date": record.created_at.strftime("%d %b"),
                    "bmi": record.bmi,
                    "weight": record.weight,
                    "category": record.bmi_category,
                }
                for record in records
            ],
        }
    )


@app.errorhandler(RequestEntityTooLarge)
def handle_request_too_large(_error):
    flash("Uploaded content is too large.", "danger")
    return redirect(url_for("dashboard"))


def seed_demo_data() -> None:
    demo_email = "demo@example.com"
    demo_user = User.query.filter_by(email=demo_email).first()
    if demo_user:
        return

    demo_user = User(fullname="Demo User", email=demo_email)
    demo_user.set_password("Demo@123")
    db.session.add(demo_user)
    db.session.flush()

    sample_records = [
        BMIRecord(
            user_id=demo_user.id,
            age=22,
            gender="Female",
            height=165.0,
            weight=52.0,
            bmi=19.1,
            bmi_category="Normal",
            health_risk="Low Risk",
            diet_plan="Balanced diet, fruits, vegetables, whole grains",
            created_at=datetime.utcnow(),
        ),
        BMIRecord(
            user_id=demo_user.id,
            age=23,
            gender="Female",
            height=165.0,
            weight=55.0,
            bmi=20.2,
            bmi_category="Normal",
            health_risk="Low Risk",
            diet_plan="Balanced diet, fruits, vegetables, whole grains",
            created_at=datetime.utcnow(),
        ),
        BMIRecord(
            user_id=demo_user.id,
            age=23,
            gender="Female",
            height=165.0,
            weight=60.0,
            bmi=22.04,
            bmi_category="Normal",
            health_risk="Low Risk",
            diet_plan="Balanced diet, fruits, vegetables, whole grains",
            created_at=datetime.utcnow(),
        ),
    ]
    db.session.add_all(sample_records)
    db.session.commit()


@app.cli.command("init-db")
def init_db_command():
    with app.app_context():
        db.create_all()
        seed_demo_data()
    print("Database tables created.")


with app.app_context():
    if app.config.get("AUTO_CREATE_TABLES", True):
        db.create_all()
        seed_demo_data()


if __name__ == "__main__":
    app.run(debug=True)

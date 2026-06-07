from __future__ import annotations

import os
from urllib.parse import quote_plus


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "change-this-secret-key")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    AUTO_CREATE_TABLES = os.getenv("AUTO_CREATE_TABLES", "1") == "1"

    @staticmethod
    def database_uri() -> str:
        database_url = os.getenv("DATABASE_URL")
        if database_url:
            return database_url

        mysql_host = os.getenv("MYSQL_HOST")
        mysql_port = os.getenv("MYSQL_PORT", "3306")
        mysql_user = os.getenv("MYSQL_USER")
        mysql_password = os.getenv("MYSQL_PASSWORD", "")
        mysql_db = os.getenv("MYSQL_DB")

        if mysql_host and mysql_user and mysql_db:
            return (
                f"mysql+pymysql://{quote_plus(mysql_user)}:{quote_plus(mysql_password)}"
                f"@{mysql_host}:{mysql_port}/{mysql_db}?charset=utf8mb4"
            )

        base_dir = os.path.abspath(os.path.dirname(__file__))
        return f"sqlite:///{os.path.join(base_dir, 'bmi_health_predictor.db')}"

    SQLALCHEMY_DATABASE_URI = database_uri.__func__()

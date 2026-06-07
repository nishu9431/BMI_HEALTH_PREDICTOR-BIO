CREATE DATABASE IF NOT EXISTS bmi_health_predictor CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE bmi_health_predictor;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    fullname VARCHAR(120) NOT NULL,
    email VARCHAR(120) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS bmi_records (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    age INT NOT NULL,
    gender VARCHAR(20) NOT NULL,
    height DECIMAL(6,2) NOT NULL,
    weight DECIMAL(6,2) NOT NULL,
    bmi DECIMAL(6,2) NOT NULL,
    bmi_category VARCHAR(30) NOT NULL,
    health_risk VARCHAR(30) NOT NULL,
    diet_plan TEXT NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_bmi_records_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE INDEX idx_bmi_records_user_id ON bmi_records(user_id);
CREATE INDEX idx_bmi_records_created_at ON bmi_records(created_at);
CREATE INDEX idx_bmi_records_category ON bmi_records(bmi_category);
CREATE INDEX idx_bmi_records_health_risk ON bmi_records(health_risk);

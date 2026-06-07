USE bmi_health_predictor;

INSERT INTO users (fullname, email, password, created_at)
VALUES
('Demo User', 'demo@example.com', 'pbkdf2:sha256:1000000$JUxDZaub$e8458d0acc38e38cef8e099b6908ddc11fe71bf3c94d661f7011708ea5feb4ae', NOW());

INSERT INTO bmi_records (user_id, age, gender, height, weight, bmi, bmi_category, health_risk, diet_plan, created_at)
VALUES
(1, 22, 'Female', 165.00, 52.00, 19.10, 'Normal', 'Low Risk', 'Balanced diet, fruits, vegetables, whole grains', DATE_SUB(NOW(), INTERVAL 30 DAY)),
(1, 23, 'Female', 165.00, 55.00, 20.20, 'Normal', 'Low Risk', 'Balanced diet, fruits, vegetables, whole grains', DATE_SUB(NOW(), INTERVAL 15 DAY)),
(1, 23, 'Female', 165.00, 60.00, 22.04, 'Normal', 'Low Risk', 'Balanced diet, fruits, vegetables, whole grains', NOW());

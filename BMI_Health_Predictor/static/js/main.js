document.addEventListener('DOMContentLoaded', () => {
    const themeToggle = document.querySelector('[data-theme-toggle]');
    const root = document.documentElement;

    const setTheme = (theme) => {
        root.setAttribute('data-bs-theme', theme);
        localStorage.setItem('bmi-theme', theme);
        if (themeToggle) {
            themeToggle.innerHTML = theme === 'dark'
                ? '<i class="bi bi-sun-fill me-1"></i>Light mode'
                : '<i class="bi bi-moon-stars-fill me-1"></i>Dark mode';
        }
    };

    const savedTheme = localStorage.getItem('bmi-theme');
    const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
    setTheme(savedTheme || (prefersDark ? 'dark' : 'light'));

    if (themeToggle) {
        themeToggle.addEventListener('click', () => {
            const currentTheme = root.getAttribute('data-bs-theme') || 'light';
            setTheme(currentTheme === 'dark' ? 'light' : 'dark');
        });
    }

    const bmiForm = document.querySelector('[data-bmi-live-form]');
    if (bmiForm) {
        const heightInput = bmiForm.querySelector('[name="height"]');
        const weightInput = bmiForm.querySelector('[name="weight"]');
        const bmiValue = document.querySelector('[data-live-bmi]');
        const bmiCategory = document.querySelector('[data-live-category]');
        const bmiRisk = document.querySelector('[data-live-risk]');
        const bmiTip = document.querySelector('[data-live-tip]');

        const updatePreview = () => {
            const height = Number.parseFloat(heightInput.value);
            const weight = Number.parseFloat(weightInput.value);

            if (!height || !weight) {
                if (bmiValue) bmiValue.textContent = '--';
                if (bmiCategory) bmiCategory.textContent = 'Waiting for input';
                if (bmiRisk) bmiRisk.textContent = '-';
                return;
            }

            const bmi = weight / Math.pow(height / 100, 2);
            let category = 'Obese';
            let risk = 'High Risk';
            let riskClass = 'danger';
            let tip = 'Reduce high-calorie foods and keep a regular exercise routine.';

            if (bmi < 18.5) {
                category = 'Underweight';
                risk = 'Moderate Risk';
                riskClass = 'warning';
                tip = 'Increase nutrient-dense meals and protein-rich foods.';
            } else if (bmi < 25) {
                category = 'Normal';
                risk = 'Low Risk';
                riskClass = 'success';
                tip = 'Maintain a balanced diet and consistent physical activity.';
            } else if (bmi < 30) {
                category = 'Overweight';
                risk = 'Moderate Risk';
                riskClass = 'warning';
                tip = 'Choose low-calorie meals and add brisk walks or cardio.';
            }

            if (bmiValue) bmiValue.textContent = bmi.toFixed(2);
            if (bmiCategory) bmiCategory.textContent = category;
            if (bmiRisk) {
                bmiRisk.textContent = risk;
                bmiRisk.className = `badge badge-soft-${riskClass}`;
            }
            if (bmiTip) bmiTip.textContent = tip;
        };

        [heightInput, weightInput].forEach((input) => {
            input.addEventListener('input', updatePreview);
        });
        updatePreview();
    }

    const dashboardDataElement = document.getElementById('dashboard-chart-data');
    if (dashboardDataElement && document.getElementById('bmiHistoryChart')) {
        const dashboardData = {
            labels: JSON.parse(dashboardDataElement.dataset.labels || '[]'),
            bmiValues: JSON.parse(dashboardDataElement.dataset.bmiValues || '[]'),
            categoryLabels: JSON.parse(dashboardDataElement.dataset.categoryLabels || '[]'),
            categoryValues: JSON.parse(dashboardDataElement.dataset.categoryValues || '[]')
        };

        new Chart(document.getElementById('bmiHistoryChart'), {
            type: 'line',
            data: {
                labels: dashboardData.labels,
                datasets: [{
                    label: 'BMI',
                    data: dashboardData.bmiValues,
                    borderColor: '#0f766e',
                    backgroundColor: 'rgba(15, 118, 110, 0.18)',
                    fill: true,
                    tension: 0.35,
                    pointRadius: 4,
                    pointBackgroundColor: '#22c55e'
                }]
            },
            options: chartOptions('BMI')
        });

        if (document.getElementById('categoryChart')) {
            new Chart(document.getElementById('categoryChart'), {
                type: 'doughnut',
                data: {
                    labels: dashboardData.categoryLabels,
                    datasets: [{
                        data: dashboardData.categoryValues,
                        backgroundColor: ['#f59e0b', '#16a34a', '#0f766e', '#ef4444']
                    }]
                },
                options: { responsive: true, plugins: { legend: { position: 'bottom' } } }
            });
        }
    }

    const reportDataElement = document.getElementById('report-chart-data');
    if (reportDataElement && document.getElementById('reportCategoryChart')) {
        const reportData = {
            categories: JSON.parse(reportDataElement.dataset.categories || '[]'),
            categoryValues: JSON.parse(reportDataElement.dataset.categoryValues || '[]'),
            risks: JSON.parse(reportDataElement.dataset.risks || '[]'),
            riskValues: JSON.parse(reportDataElement.dataset.riskValues || '[]')
        };

        new Chart(document.getElementById('reportCategoryChart'), {
            type: 'bar',
            data: {
                labels: reportData.categories,
                datasets: [{
                    label: 'Records',
                    data: reportData.categoryValues,
                    backgroundColor: ['#f59e0b', '#16a34a', '#0f766e', '#ef4444']
                }]
            },
            options: chartOptions('Records')
        });

        new Chart(document.getElementById('riskChart'), {
            type: 'pie',
            data: {
                labels: reportData.risks,
                datasets: [{
                    data: reportData.riskValues,
                    backgroundColor: ['#16a34a', '#f59e0b', '#ef4444']
                }]
            },
            options: { responsive: true, plugins: { legend: { position: 'bottom' } } }
        });
    }

    document.querySelectorAll('[data-confirm-delete]').forEach((form) => {
        form.addEventListener('submit', (event) => {
            const confirmed = window.confirm('Delete this BMI record? This action cannot be undone.');
            if (!confirmed) {
                event.preventDefault();
            }
        });
    });
});

function chartOptions(yLabel) {
    return {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
            x: { grid: { display: false } },
            y: { beginAtZero: true, title: { display: true, text: yLabel } }
        },
        plugins: {
            legend: { display: false }
        }
    };
}

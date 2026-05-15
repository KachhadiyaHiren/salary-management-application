"""
TDD Tests: Salary Insights API

These tests were written BEFORE the implementation (Red phase).
They define the expected behavior of all analytics/insight endpoints.
"""
import pytest


def create_employee(client, **overrides):
    base = {
        "full_name": "Test User",
        "email": "test@example.com",
        "job_title": "Engineer",
        "department": "Engineering",
        "country": "India",
        "salary": 60000.0,
        "currency": "USD",
        "employment_type": "full_time",
        "hire_date": "2021-01-10",
    }
    base.update(overrides)
    return client.post("/api/employees", json=base).json()


class TestOrgSummary:
    def test_summary_returns_200(self, client):
        response = client.get("/api/insights/summary")
        assert response.status_code == 200

    def test_summary_structure(self, client):
        response = client.get("/api/insights/summary")
        data = response.json()
        for field in ["total_employees", "avg_salary", "min_salary", "max_salary",
                      "total_payroll", "countries_count", "departments_count", "job_titles_count"]:
            assert field in data

    def test_summary_empty_db(self, client):
        data = client.get("/api/insights/summary").json()
        assert data["total_employees"] == 0

    def test_summary_total_employees_count(self, client):
        create_employee(client, email="a@x.com")
        create_employee(client, email="b@x.com")
        data = client.get("/api/insights/summary").json()
        assert data["total_employees"] == 2

    def test_summary_avg_salary_calculation(self, client):
        create_employee(client, email="a@x.com", salary=40000)
        create_employee(client, email="b@x.com", salary=60000)
        data = client.get("/api/insights/summary").json()
        assert data["avg_salary"] == 50000.0

    def test_summary_total_payroll(self, client):
        create_employee(client, email="a@x.com", salary=40000)
        create_employee(client, email="b@x.com", salary=60000)
        data = client.get("/api/insights/summary").json()
        assert data["total_payroll"] == 100000.0


class TestCountryInsights:
    def test_all_countries_returns_200(self, client):
        response = client.get("/api/insights/countries")
        assert response.status_code == 200

    def test_all_countries_returns_list(self, client):
        create_employee(client, email="a@x.com", country="India")
        response = client.get("/api/insights/countries")
        assert isinstance(response.json(), list)

    def test_country_insight_min_max_avg(self, client):
        create_employee(client, email="a@x.com", country="India", salary=30000)
        create_employee(client, email="b@x.com", country="India", salary=90000)
        create_employee(client, email="c@x.com", country="India", salary=60000)
        data = client.get("/api/insights/countries/India").json()
        assert data["min_salary"] == 30000
        assert data["max_salary"] == 90000
        assert data["avg_salary"] == 60000.0

    def test_country_insight_nonexistent_returns_404(self, client):
        response = client.get("/api/insights/countries/Narnia")
        assert response.status_code == 404

    def test_country_insight_total_employees(self, client):
        create_employee(client, email="a@x.com", country="India")
        create_employee(client, email="b@x.com", country="India")
        create_employee(client, email="c@x.com", country="USA")
        data = client.get("/api/insights/countries/India").json()
        assert data["total_employees"] == 2

    def test_country_insight_structure(self, client):
        create_employee(client, email="a@x.com", country="India")
        data = client.get("/api/insights/countries/India").json()
        for field in ["country", "total_employees", "min_salary", "max_salary", "avg_salary"]:
            assert field in data


class TestJobTitleInsights:
    def test_job_titles_returns_200(self, client):
        response = client.get("/api/insights/job-titles")
        assert response.status_code == 200

    def test_job_titles_returns_list(self, client):
        create_employee(client, email="a@x.com")
        response = client.get("/api/insights/job-titles")
        assert isinstance(response.json(), list)

    def test_job_titles_avg_salary(self, client):
        create_employee(client, email="a@x.com", job_title="Engineer", country="India", salary=60000)
        create_employee(client, email="b@x.com", job_title="Engineer", country="India", salary=80000)
        data = client.get("/api/insights/job-titles?country=India").json()
        engineer = next(r for r in data if r["job_title"] == "Engineer")
        assert engineer["avg_salary"] == 70000.0

    def test_job_titles_filter_by_country(self, client):
        create_employee(client, email="a@x.com", job_title="Designer", country="India")
        create_employee(client, email="b@x.com", job_title="Designer", country="USA")
        data = client.get("/api/insights/job-titles?country=India").json()
        assert all(r["country"] == "India" for r in data)

    def test_job_titles_structure(self, client):
        create_employee(client, email="a@x.com")
        data = client.get("/api/insights/job-titles").json()
        for field in ["job_title", "country", "total_employees", "avg_salary", "min_salary", "max_salary"]:
            assert field in data[0]


class TestDepartmentInsights:
    def test_departments_returns_200(self, client):
        response = client.get("/api/insights/departments")
        assert response.status_code == 200

    def test_departments_avg_salary(self, client):
        create_employee(client, email="a@x.com", department="Engineering", salary=80000)
        create_employee(client, email="b@x.com", department="Engineering", salary=100000)
        create_employee(client, email="c@x.com", department="HR", salary=50000)
        data = client.get("/api/insights/departments").json()
        eng = next(r for r in data if r["department"] == "Engineering")
        assert eng["avg_salary"] == 90000.0

    def test_departments_structure(self, client):
        create_employee(client, email="a@x.com")
        data = client.get("/api/insights/departments").json()
        for field in ["department", "total_employees", "avg_salary", "min_salary", "max_salary"]:
            assert field in data[0]


class TestSalaryDistribution:
    def test_distribution_returns_200(self, client):
        response = client.get("/api/insights/salary-distribution")
        assert response.status_code == 200

    def test_distribution_returns_list(self, client):
        create_employee(client, email="a@x.com", salary=25000)
        response = client.get("/api/insights/salary-distribution")
        assert isinstance(response.json(), list)

    def test_distribution_percentages_sum_to_100(self, client):
        for i, salary in enumerate([25000, 45000, 75000, 120000, 200000]):
            create_employee(client, email=f"e{i}@x.com", salary=salary)
        data = client.get("/api/insights/salary-distribution").json()
        total_pct = sum(b["percentage"] for b in data)
        assert abs(total_pct - 100.0) < 0.01

    def test_distribution_structure(self, client):
        create_employee(client, email="a@x.com", salary=50000)
        data = client.get("/api/insights/salary-distribution").json()
        for field in ["band", "count", "percentage"]:
            assert field in data[0]


class TestTopEarners:
    def test_top_earners_returns_200(self, client):
        response = client.get("/api/insights/top-earners")
        assert response.status_code == 200

    def test_top_earners_returns_correct_limit(self, client):
        for i in range(15):
            create_employee(client, email=f"e{i}@x.com", salary=50000 + i * 1000)
        data = client.get("/api/insights/top-earners?limit=5").json()
        assert len(data) == 5

    def test_top_earners_ordered_by_salary_desc(self, client):
        salaries = [80000, 50000, 120000, 95000]
        for i, salary in enumerate(salaries):
            create_employee(client, email=f"e{i}@x.com", salary=salary)
        data = client.get("/api/insights/top-earners").json()
        returned_salaries = [e["salary"] for e in data]
        assert returned_salaries == sorted(returned_salaries, reverse=True)

    def test_top_earners_structure(self, client):
        create_employee(client, email="a@x.com")
        data = client.get("/api/insights/top-earners").json()
        for field in ["id", "full_name", "job_title", "department", "country", "salary"]:
            assert field in data[0]

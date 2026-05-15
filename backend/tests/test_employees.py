"""
TDD Tests: Employee CRUD API

These tests were written BEFORE the implementation (Red phase).
They define the expected behavior of the employee endpoints.
"""
import pytest


SAMPLE_EMPLOYEE = {
    "full_name": "Alice Johnson",
    "email": "alice.johnson@example.com",
    "job_title": "Software Engineer",
    "department": "Engineering",
    "country": "United States",
    "salary": 95000.0,
    "currency": "USD",
    "employment_type": "full_time",
    "hire_date": "2022-03-15",
}


class TestCreateEmployee:
    def test_create_employee_returns_201(self, client):
        response = client.post("/api/employees", json=SAMPLE_EMPLOYEE)
        assert response.status_code == 201

    def test_create_employee_returns_correct_data(self, client):
        response = client.post("/api/employees", json=SAMPLE_EMPLOYEE)
        data = response.json()
        assert data["full_name"] == SAMPLE_EMPLOYEE["full_name"]
        assert data["email"] == SAMPLE_EMPLOYEE["email"]
        assert data["job_title"] == SAMPLE_EMPLOYEE["job_title"]
        assert data["salary"] == SAMPLE_EMPLOYEE["salary"]
        assert "id" in data

    def test_create_employee_assigns_uuid(self, client):
        response = client.post("/api/employees", json=SAMPLE_EMPLOYEE)
        data = response.json()
        assert len(data["id"]) == 36  # UUID format

    def test_create_employee_with_negative_salary_returns_422(self, client):
        bad = {**SAMPLE_EMPLOYEE, "salary": -5000}
        response = client.post("/api/employees", json=bad)
        assert response.status_code == 422

    def test_create_employee_with_empty_name_returns_422(self, client):
        bad = {**SAMPLE_EMPLOYEE, "full_name": "   "}
        response = client.post("/api/employees", json=bad)
        assert response.status_code == 422

    def test_create_duplicate_email_returns_error(self, client):
        client.post("/api/employees", json=SAMPLE_EMPLOYEE)
        response = client.post("/api/employees", json=SAMPLE_EMPLOYEE)
        assert response.status_code in (400, 409, 422, 500)

    def test_create_employee_missing_required_field_returns_422(self, client):
        incomplete = {k: v for k, v in SAMPLE_EMPLOYEE.items() if k != "email"}
        response = client.post("/api/employees", json=incomplete)
        assert response.status_code == 422


class TestGetEmployee:
    def test_get_employee_returns_200(self, client):
        created = client.post("/api/employees", json=SAMPLE_EMPLOYEE).json()
        response = client.get(f"/api/employees/{created['id']}")
        assert response.status_code == 200

    def test_get_employee_returns_correct_data(self, client):
        created = client.post("/api/employees", json=SAMPLE_EMPLOYEE).json()
        response = client.get(f"/api/employees/{created['id']}")
        data = response.json()
        assert data["full_name"] == SAMPLE_EMPLOYEE["full_name"]
        assert data["salary"] == SAMPLE_EMPLOYEE["salary"]

    def test_get_nonexistent_employee_returns_404(self, client):
        response = client.get("/api/employees/nonexistent-id")
        assert response.status_code == 404


class TestListEmployees:
    def _create_employees(self, client, count=3):
        employees = []
        for i in range(count):
            emp = {**SAMPLE_EMPLOYEE, "email": f"user{i}@example.com", "full_name": f"User {i}"}
            employees.append(client.post("/api/employees", json=emp).json())
        return employees

    def test_list_employees_returns_200(self, client):
        response = client.get("/api/employees")
        assert response.status_code == 200

    def test_list_employees_returns_paginated_structure(self, client):
        response = client.get("/api/employees")
        data = response.json()
        assert "total" in data
        assert "page" in data
        assert "page_size" in data
        assert "employees" in data

    def test_list_employees_pagination(self, client):
        self._create_employees(client, 5)
        response = client.get("/api/employees?page=1&page_size=2")
        data = response.json()
        assert len(data["employees"]) == 2
        assert data["total"] == 5

    def test_list_employees_search_by_name(self, client):
        self._create_employees(client, 3)
        response = client.get("/api/employees?search=User 1")
        data = response.json()
        assert any("User 1" in e["full_name"] for e in data["employees"])

    def test_list_employees_filter_by_country(self, client):
        emp_india = {**SAMPLE_EMPLOYEE, "email": "india@example.com", "country": "India"}
        client.post("/api/employees", json=SAMPLE_EMPLOYEE)
        client.post("/api/employees", json=emp_india)
        response = client.get("/api/employees?country=India")
        data = response.json()
        assert all(e["country"] == "India" for e in data["employees"])

    def test_list_employees_empty_db_returns_zero(self, client):
        response = client.get("/api/employees")
        data = response.json()
        assert data["total"] == 0
        assert data["employees"] == []


class TestUpdateEmployee:
    def test_update_employee_returns_200(self, client):
        created = client.post("/api/employees", json=SAMPLE_EMPLOYEE).json()
        response = client.put(f"/api/employees/{created['id']}", json={"salary": 110000.0})
        assert response.status_code == 200

    def test_update_employee_changes_salary(self, client):
        created = client.post("/api/employees", json=SAMPLE_EMPLOYEE).json()
        response = client.put(f"/api/employees/{created['id']}", json={"salary": 110000.0})
        assert response.json()["salary"] == 110000.0

    def test_update_employee_partial_update(self, client):
        created = client.post("/api/employees", json=SAMPLE_EMPLOYEE).json()
        response = client.put(
            f"/api/employees/{created['id']}", json={"job_title": "Senior Engineer"}
        )
        data = response.json()
        assert data["job_title"] == "Senior Engineer"
        assert data["full_name"] == SAMPLE_EMPLOYEE["full_name"]  # unchanged

    def test_update_nonexistent_employee_returns_404(self, client):
        response = client.put("/api/employees/nonexistent-id", json={"salary": 100000})
        assert response.status_code == 404

    def test_update_employee_with_negative_salary_returns_422(self, client):
        created = client.post("/api/employees", json=SAMPLE_EMPLOYEE).json()
        response = client.put(f"/api/employees/{created['id']}", json={"salary": -1})
        assert response.status_code == 422


class TestDeleteEmployee:
    def test_delete_employee_returns_204(self, client):
        created = client.post("/api/employees", json=SAMPLE_EMPLOYEE).json()
        response = client.delete(f"/api/employees/{created['id']}")
        assert response.status_code == 204

    def test_deleted_employee_is_not_found(self, client):
        created = client.post("/api/employees", json=SAMPLE_EMPLOYEE).json()
        client.delete(f"/api/employees/{created['id']}")
        response = client.get(f"/api/employees/{created['id']}")
        assert response.status_code == 404

    def test_delete_nonexistent_employee_returns_404(self, client):
        response = client.delete("/api/employees/nonexistent-id")
        assert response.status_code == 404

    def test_delete_decrements_total(self, client):
        created = client.post("/api/employees", json=SAMPLE_EMPLOYEE).json()
        before = client.get("/api/employees").json()["total"]
        client.delete(f"/api/employees/{created['id']}")
        after = client.get("/api/employees").json()["total"]
        assert after == before - 1


class TestFilterOptions:
    def test_filter_options_returns_lists(self, client):
        client.post("/api/employees", json=SAMPLE_EMPLOYEE)
        response = client.get("/api/employees/filters")
        data = response.json()
        assert "countries" in data
        assert "departments" in data
        assert "job_titles" in data
        assert isinstance(data["countries"], list)

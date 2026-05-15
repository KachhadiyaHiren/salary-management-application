import axios from "axios";

const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000",
  headers: { "Content-Type": "application/json" },
});

export interface Employee {
  id: string;
  full_name: string;
  email: string;
  job_title: string;
  department: string;
  country: string;
  salary: number;
  currency: string;
  employment_type: "full_time" | "part_time" | "contract";
  hire_date: string;
  created_at: string;
  updated_at: string;
}

export interface EmployeeCreate {
  full_name: string;
  email: string;
  job_title: string;
  department: string;
  country: string;
  salary: number;
  currency?: string;
  employment_type?: string;
  hire_date: string;
}

export interface PaginatedEmployees {
  total: number;
  page: number;
  page_size: number;
  employees: Employee[];
}

export interface OrgSummary {
  total_employees: number;
  avg_salary: number;
  min_salary: number;
  max_salary: number;
  total_payroll: number;
  countries_count: number;
  departments_count: number;
  job_titles_count: number;
}

export interface CountryInsight {
  country: string;
  total_employees: number;
  min_salary: number;
  max_salary: number;
  avg_salary: number;
}

export interface JobTitleInsight {
  job_title: string;
  country: string;
  total_employees: number;
  avg_salary: number;
  min_salary: number;
  max_salary: number;
}

export interface DepartmentInsight {
  department: string;
  total_employees: number;
  avg_salary: number;
  min_salary: number;
  max_salary: number;
}

export interface SalaryBand {
  band: string;
  count: number;
  percentage: number;
}

export interface TopEarner {
  id: string;
  full_name: string;
  job_title: string;
  department: string;
  country: string;
  salary: number;
}

export interface FilterOptions {
  countries: string[];
  departments: string[];
  job_titles: string[];
}

// Employees
export const getEmployees = (params: Record<string, string | number>) =>
  api.get<PaginatedEmployees>("/api/employees", { params }).then((r) => r.data);

export const getEmployee = (id: string) =>
  api.get<Employee>(`/api/employees/${id}`).then((r) => r.data);

export const createEmployee = (data: EmployeeCreate) =>
  api.post<Employee>("/api/employees", data).then((r) => r.data);

export const updateEmployee = (id: string, data: Partial<EmployeeCreate>) =>
  api.put<Employee>(`/api/employees/${id}`, data).then((r) => r.data);

export const deleteEmployee = (id: string) =>
  api.delete(`/api/employees/${id}`);

export const getFilterOptions = () =>
  api.get<FilterOptions>("/api/employees/filters").then((r) => r.data);

// Insights
export const getOrgSummary = () =>
  api.get<OrgSummary>("/api/insights/summary").then((r) => r.data);

export const getCountryInsights = () =>
  api.get<CountryInsight[]>("/api/insights/countries").then((r) => r.data);

export const getJobTitleInsights = (country?: string) =>
  api
    .get<JobTitleInsight[]>("/api/insights/job-titles", {
      params: country ? { country } : {},
    })
    .then((r) => r.data);

export const getDepartmentInsights = () =>
  api.get<DepartmentInsight[]>("/api/insights/departments").then((r) => r.data);

export const getSalaryDistribution = () =>
  api.get<SalaryBand[]>("/api/insights/salary-distribution").then((r) => r.data);

export const getTopEarners = (limit = 10) =>
  api.get<TopEarner[]>("/api/insights/top-earners", { params: { limit } }).then((r) => r.data);

export default api;

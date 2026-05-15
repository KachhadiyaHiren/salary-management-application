"use client";
import { useEffect, useState, useCallback } from "react";
import {
  Plus, Search, ChevronLeft, ChevronRight, Pencil, Trash2, Users,
  ChevronsUpDown,
} from "lucide-react";
import {
  getEmployees, getFilterOptions, deleteEmployee,
  PaginatedEmployees, FilterOptions, Employee,
} from "@/lib/api";
import EmployeeModal from "@/components/EmployeeModal";

const fmt = (n: number) =>
  new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 }).format(n);

const EMPLOYMENT_LABELS: Record<string, string> = {
  full_time: "Full-time",
  part_time: "Part-time",
  contract: "Contract",
};

export default function EmployeesPage() {
  const [data, setData] = useState<PaginatedEmployees | null>(null);
  const [filters, setFilters] = useState<FilterOptions | null>(null);
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState("");
  const [country, setCountry] = useState("");
  const [department, setDepartment] = useState("");
  const [sortBy, setSortBy] = useState("full_name");
  const [sortDir, setSortDir] = useState<"asc" | "desc">("asc");
  const [loading, setLoading] = useState(true);
  const [modalOpen, setModalOpen] = useState(false);
  const [editEmployee, setEditEmployee] = useState<Employee | null>(null);
  const [deleteConfirm, setDeleteConfirm] = useState<string | null>(null);

  const PAGE_SIZE = 25;

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const params: Record<string, string | number> = {
        page,
        page_size: PAGE_SIZE,
        sort_by: sortBy,
        sort_dir: sortDir,
      };
      if (search) params.search = search;
      if (country) params.country = country;
      if (department) params.department = department;
      const result = await getEmployees(params);
      setData(result);
    } finally {
      setLoading(false);
    }
  }, [page, search, country, department, sortBy, sortDir]);

  useEffect(() => { load(); }, [load]);
  useEffect(() => {
    getFilterOptions().then(setFilters);
  }, []);

  const handleSort = (col: string) => {
    if (sortBy === col) setSortDir((d) => (d === "asc" ? "desc" : "asc"));
    else { setSortBy(col); setSortDir("asc"); }
    setPage(1);
  };

  const handleDelete = async (id: string) => {
    await deleteEmployee(id);
    setDeleteConfirm(null);
    load();
  };

  const handleSearch = (v: string) => { setSearch(v); setPage(1); };

  const totalPages = data ? Math.ceil(data.total / PAGE_SIZE) : 1;

  return (
    <>
      <div className="page-header">
        <div className="flex items-center justify-between">
          <div>
            <h2>Employees</h2>
            <p>View, add, and manage all {data?.total.toLocaleString() ?? "—"} employees</p>
          </div>
          <button className="btn btn-primary" onClick={() => { setEditEmployee(null); setModalOpen(true); }}>
            <Plus /> Add Employee
          </button>
        </div>
      </div>

      <div className="page-content">
        <div className="card">
          {/* Toolbar */}
          <div className="toolbar">
            <div className="search-input">
              <Search />
              <input
                className="form-control"
                placeholder="Search by name or email…"
                value={search}
                onChange={(e) => handleSearch(e.target.value)}
              />
            </div>
            <select className="form-control filter-select" value={country} onChange={(e) => { setCountry(e.target.value); setPage(1); }}>
              <option value="">All Countries</option>
              {filters?.countries.map((c) => <option key={c}>{c}</option>)}
            </select>
            <select className="form-control filter-select" value={department} onChange={(e) => { setDepartment(e.target.value); setPage(1); }}>
              <option value="">All Departments</option>
              {filters?.departments.map((d) => <option key={d}>{d}</option>)}
            </select>
          </div>

          {/* Table */}
          <div className="table-wrapper">
            {loading ? (
              <div className="loading"><div className="spinner" /></div>
            ) : data?.employees.length === 0 ? (
              <div className="empty-state">
                <Users />
                <h3>No employees found</h3>
                <p>Try adjusting your search or filters</p>
              </div>
            ) : (
              <table>
                <thead>
                  <tr>
                    {[
                      { key: "full_name", label: "Name" },
                      { key: "job_title", label: "Job Title" },
                      { key: "department", label: "Department" },
                      { key: "country", label: "Country" },
                      { key: "salary", label: "Salary" },
                      { key: "employment_type", label: "Type" },
                      { key: "hire_date", label: "Hire Date" },
                    ].map(({ key, label }) => (
                      <th key={key} onClick={() => handleSort(key)}>
                        <span style={{ display: "inline-flex", alignItems: "center", gap: 4 }}>
                          {label}
                          <ChevronsUpDown size={12} style={{ opacity: sortBy === key ? 1 : 0.3 }} />
                        </span>
                      </th>
                    ))}
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {data?.employees.map((emp) => (
                    <tr key={emp.id}>
                      <td>
                        <div className="font-semibold">{emp.full_name}</div>
                        <div className="text-xs text-muted">{emp.email}</div>
                      </td>
                      <td className="text-muted">{emp.job_title}</td>
                      <td><span className="badge badge-primary">{emp.department}</span></td>
                      <td className="text-muted">{emp.country}</td>
                      <td className="salary-cell salary-positive">{fmt(emp.salary)}</td>
                      <td>
                        <span className={`badge ${emp.employment_type === "full_time" ? "badge-accent" : emp.employment_type === "contract" ? "badge-warning" : "badge-gray"}`}>
                          {EMPLOYMENT_LABELS[emp.employment_type]}
                        </span>
                      </td>
                      <td className="text-muted">{emp.hire_date}</td>
                      <td>
                        <div className="flex gap-2">
                          <button className="btn btn-ghost btn-sm btn-icon" title="Edit"
                            onClick={() => { setEditEmployee(emp); setModalOpen(true); }}>
                            <Pencil size={14} />
                          </button>
                          <button className="btn btn-danger btn-sm btn-icon" title="Delete"
                            onClick={() => setDeleteConfirm(emp.id)}>
                            <Trash2 size={14} />
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>

          {/* Pagination */}
          {data && data.total > 0 && (
            <div className="pagination">
              <span>Showing {((page - 1) * PAGE_SIZE) + 1}–{Math.min(page * PAGE_SIZE, data.total)} of {data.total.toLocaleString()}</span>
              <div className="page-buttons">
                <button className="page-btn" onClick={() => setPage(1)} disabled={page === 1}><ChevronLeft size={14} /></button>
                {Array.from({ length: Math.min(5, totalPages) }, (_, i) => {
                  let p = i + 1;
                  if (totalPages > 5) {
                    const start = Math.max(1, Math.min(page - 2, totalPages - 4));
                    p = start + i;
                  }
                  return (
                    <button key={p} className={`page-btn ${page === p ? "active" : ""}`} onClick={() => setPage(p)}>{p}</button>
                  );
                })}
                <button className="page-btn" onClick={() => setPage(totalPages)} disabled={page === totalPages}><ChevronRight size={14} /></button>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Employee Modal */}
      {modalOpen && (
        <EmployeeModal
          employee={editEmployee}
          filters={filters}
          onClose={() => setModalOpen(false)}
          onSaved={() => { setModalOpen(false); load(); }}
        />
      )}

      {/* Delete Confirm */}
      {deleteConfirm && (
        <div className="modal-overlay" onClick={() => setDeleteConfirm(null)}>
          <div className="modal" style={{ maxWidth: 420 }} onClick={(e) => e.stopPropagation()}>
            <div className="modal-header"><h3>Delete Employee</h3></div>
            <div className="modal-body">
              <p style={{ color: "var(--text-2)" }}>This action cannot be undone. The employee record will be permanently removed.</p>
              <div className="modal-footer">
                <button className="btn btn-ghost" onClick={() => setDeleteConfirm(null)}>Cancel</button>
                <button className="btn btn-danger" onClick={() => handleDelete(deleteConfirm)}>Delete</button>
              </div>
            </div>
          </div>
        </div>
      )}
    </>
  );
}

"use client";
import { useState } from "react";
import { X } from "lucide-react";
import { Employee, EmployeeCreate, FilterOptions, createEmployee, updateEmployee } from "@/lib/api";

interface Props {
  employee: Employee | null;
  filters: FilterOptions | null;
  onClose: () => void;
  onSaved: () => void;
}

const COUNTRIES = [
  "United States","India","United Kingdom","Canada","Germany",
  "Australia","Brazil","France","Netherlands","Singapore",
];

const DEPARTMENTS = [
  "Engineering","Product","Design","Marketing","Sales",
  "HR","Finance","Legal","Operations","Customer Success",
];

const JOB_TITLES = [
  "Software Engineer","Senior Software Engineer","Staff Engineer","Engineering Manager",
  "Product Manager","Senior Product Manager","UX Designer","UI Designer","Product Designer",
  "Marketing Manager","Content Strategist","Growth Analyst","Account Executive",
  "Sales Manager","Business Development Rep","HR Business Partner","Recruiter","HR Manager",
  "Financial Analyst","Controller","CFO","Legal Counsel","Compliance Officer",
  "Operations Analyst","Operations Manager","Customer Success Manager","Support Specialist",
  "Data Analyst","Data Scientist","ML Engineer","DevOps Engineer","Security Engineer","QA Engineer",
];

export default function EmployeeModal({ employee, filters, onClose, onSaved }: Props) {
  const isEdit = !!employee;

  const [form, setForm] = useState<EmployeeCreate>({
    full_name: employee?.full_name ?? "",
    email: employee?.email ?? "",
    job_title: employee?.job_title ?? "",
    department: employee?.department ?? "",
    country: employee?.country ?? "",
    salary: employee?.salary ?? 0,
    currency: employee?.currency ?? "USD",
    employment_type: employee?.employment_type ?? "full_time",
    hire_date: employee?.hire_date ?? new Date().toISOString().split("T")[0],
  });

  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const set = (k: keyof EmployeeCreate, v: string | number) =>
    setForm((f) => ({ ...f, [k]: v }));

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      if (isEdit) await updateEmployee(employee.id, form);
      else await createEmployee(form);
      onSaved();
    } catch (err: unknown) {
      const msg = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail;
      setError(msg ?? "Something went wrong. Please try again.");
    } finally {
      setSubmitting(false);
    }
  };

  const countryList = filters?.countries ?? COUNTRIES;
  const deptList = filters?.departments ?? DEPARTMENTS;
  const titleList = filters?.job_titles ?? JOB_TITLES;

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h3>{isEdit ? "Edit Employee" : "Add New Employee"}</h3>
          <button className="btn btn-ghost btn-icon" onClick={onClose}><X size={18} /></button>
        </div>
        <div className="modal-body">
          <form onSubmit={handleSubmit}>
            <div className="form-grid">
              <div className="form-group">
                <label className="form-label">Full Name *</label>
                <input className="form-control" required value={form.full_name}
                  onChange={(e) => set("full_name", e.target.value)} placeholder="Jane Smith" />
              </div>
              <div className="form-group">
                <label className="form-label">Email *</label>
                <input className="form-control" type="email" required value={form.email}
                  onChange={(e) => set("email", e.target.value)} placeholder="jane@company.com" />
              </div>
            </div>

            <div className="form-grid">
              <div className="form-group">
                <label className="form-label">Job Title *</label>
                <select className="form-control" required value={form.job_title}
                  onChange={(e) => set("job_title", e.target.value)}>
                  <option value="">Select…</option>
                  {titleList.map((t) => <option key={t}>{t}</option>)}
                </select>
              </div>
              <div className="form-group">
                <label className="form-label">Department *</label>
                <select className="form-control" required value={form.department}
                  onChange={(e) => set("department", e.target.value)}>
                  <option value="">Select…</option>
                  {deptList.map((d) => <option key={d}>{d}</option>)}
                </select>
              </div>
            </div>

            <div className="form-grid">
              <div className="form-group">
                <label className="form-label">Country *</label>
                <select className="form-control" required value={form.country}
                  onChange={(e) => set("country", e.target.value)}>
                  <option value="">Select…</option>
                  {countryList.map((c) => <option key={c}>{c}</option>)}
                </select>
              </div>
              <div className="form-group">
                <label className="form-label">Salary (USD) *</label>
                <input className="form-control" type="number" min={0} required value={form.salary}
                  onChange={(e) => set("salary", parseFloat(e.target.value) || 0)} placeholder="80000" />
              </div>
            </div>

            <div className="form-grid">
              <div className="form-group">
                <label className="form-label">Employment Type</label>
                <select className="form-control" value={form.employment_type}
                  onChange={(e) => set("employment_type", e.target.value)}>
                  <option value="full_time">Full-time</option>
                  <option value="part_time">Part-time</option>
                  <option value="contract">Contract</option>
                </select>
              </div>
              <div className="form-group">
                <label className="form-label">Hire Date *</label>
                <input className="form-control" type="date" required value={form.hire_date}
                  onChange={(e) => set("hire_date", e.target.value)} />
              </div>
            </div>

            {error && (
              <div style={{ padding: "10px 14px", background: "var(--danger-glow)", border: "1px solid rgba(255,77,109,0.4)", borderRadius: "var(--radius-sm)", color: "var(--danger)", fontSize: 13, marginBottom: 12 }}>
                {error}
              </div>
            )}

            <div className="modal-footer">
              <button type="button" className="btn btn-ghost" onClick={onClose}>Cancel</button>
              <button type="submit" className="btn btn-primary" disabled={submitting}>
                {submitting ? "Saving…" : isEdit ? "Save Changes" : "Add Employee"}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
}

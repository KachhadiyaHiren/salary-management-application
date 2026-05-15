"use client";
import { useEffect, useState } from "react";
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, Legend,
} from "recharts";
import {
  getCountryInsights, getDepartmentInsights, getSalaryDistribution,
  getJobTitleInsights, CountryInsight, DepartmentInsight, SalaryBand, JobTitleInsight,
} from "@/lib/api";

const fmt = (n: number) =>
  new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 }).format(n);

const COLORS = ["#6c63ff", "#00c9a7", "#f59e0b", "#ff4d6d", "#38bdf8", "#a78bfa", "#fb923c", "#34d399", "#f472b6", "#60a5fa"];

const CustomTooltip = ({ active, payload, label }: { active?: boolean; payload?: { value: number; name: string }[]; label?: string }) => {
  if (!active || !payload?.length) return null;
  return (
    <div style={{ background: "var(--surface-2)", border: "1px solid var(--border)", borderRadius: "var(--radius-sm)", padding: "10px 14px", fontSize: 13 }}>
      <p style={{ fontWeight: 600, marginBottom: 4 }}>{label}</p>
      {payload.map((p) => (
        <p key={p.name} style={{ color: "var(--accent)" }}>{p.name}: {fmt(p.value)}</p>
      ))}
    </div>
  );
};

export default function InsightsPage() {
  const [countries, setCountries] = useState<CountryInsight[]>([]);
  const [departments, setDepartments] = useState<DepartmentInsight[]>([]);
  const [distribution, setDistribution] = useState<SalaryBand[]>([]);
  const [jobTitles, setJobTitles] = useState<JobTitleInsight[]>([]);
  const [selectedCountry, setSelectedCountry] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([getCountryInsights(), getDepartmentInsights(), getSalaryDistribution()])
      .then(([c, d, s]) => { setCountries(c); setDepartments(d); setDistribution(s); })
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => {
    getJobTitleInsights(selectedCountry || undefined).then(setJobTitles);
  }, [selectedCountry]);

  if (loading) return <div className="loading"><div className="spinner" /></div>;

  const countryChartData = countries.map((c) => ({
    name: c.country.length > 14 ? c.country.slice(0, 12) + "…" : c.country,
    fullName: c.country,
    avg: c.avg_salary,
    min: c.min_salary,
    max: c.max_salary,
  }));

  const deptChartData = departments.map((d) => ({
    name: d.department,
    avg: d.avg_salary,
  }));

  // Aggregate job titles for selected country
  const jobTitleAgg: Record<string, { total: number; sumSalary: number }> = {};
  jobTitles.forEach((jt) => {
    if (!jobTitleAgg[jt.job_title]) jobTitleAgg[jt.job_title] = { total: 0, sumSalary: 0 };
    jobTitleAgg[jt.job_title].total += jt.total_employees;
    jobTitleAgg[jt.job_title].sumSalary += jt.avg_salary * jt.total_employees;
  });
  const jobTitleData = Object.entries(jobTitleAgg)
    .map(([title, { total, sumSalary }]) => ({ name: title, avg: Math.round(sumSalary / total) }))
    .sort((a, b) => b.avg - a.avg)
    .slice(0, 12);

  return (
    <>
      <div className="page-header">
        <h2>Salary Insights</h2>
        <p>Analytics and metrics across countries, departments, and job titles</p>
      </div>
      <div className="page-content">

        {/* Country Table */}
        <div className="card" style={{ marginBottom: 20 }}>
          <div className="card-header"><h3>Salary by Country</h3></div>
          <div className="table-wrapper">
            <table>
              <thead>
                <tr>
                  <th>Country</th>
                  <th>Employees</th>
                  <th>Min Salary</th>
                  <th>Avg Salary</th>
                  <th>Max Salary</th>
                </tr>
              </thead>
              <tbody>
                {countries.map((c) => (
                  <tr key={c.country}>
                    <td className="font-semibold">{c.country}</td>
                    <td><span className="badge badge-gray">{c.total_employees.toLocaleString()}</span></td>
                    <td className="text-muted">{fmt(c.min_salary)}</td>
                    <td className="salary-cell salary-positive">{fmt(c.avg_salary)}</td>
                    <td style={{ color: "var(--warning)", fontWeight: 600 }}>{fmt(c.max_salary)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* Charts row */}
        <div className="charts-grid">
          {/* Avg salary by country */}
          <div className="card">
            <div className="card-header"><h3>Avg Salary by Country</h3></div>
            <div className="card-body" style={{ height: 300 }}>
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={countryChartData} margin={{ left: 10 }}>
                  <XAxis dataKey="name" tick={{ fill: "var(--text-2)", fontSize: 11 }} />
                  <YAxis tickFormatter={(v) => `$${(v / 1000).toFixed(0)}k`} tick={{ fill: "var(--text-2)", fontSize: 11 }} />
                  <Tooltip content={<CustomTooltip />} />
                  <Bar dataKey="avg" name="Avg Salary" fill="var(--primary)" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Salary distribution pie */}
          <div className="card">
            <div className="card-header"><h3>Salary Distribution</h3></div>
            <div className="card-body" style={{ height: 300 }}>
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie data={distribution} dataKey="count" nameKey="band" cx="50%" cy="50%" outerRadius={100} label={({ band, percentage }) => `${band}: ${percentage}%`} labelLine={false}>
                    {distribution.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                  </Pie>
                  <Tooltip formatter={(v: number) => v.toLocaleString()} />
                </PieChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Avg salary by department */}
          <div className="card">
            <div className="card-header"><h3>Avg Salary by Department</h3></div>
            <div className="card-body" style={{ height: 300 }}>
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={deptChartData} layout="vertical" margin={{ left: 80, right: 20 }}>
                  <XAxis type="number" tickFormatter={(v) => `$${(v / 1000).toFixed(0)}k`} tick={{ fill: "var(--text-2)", fontSize: 11 }} />
                  <YAxis type="category" dataKey="name" tick={{ fill: "var(--text-2)", fontSize: 11 }} width={80} />
                  <Tooltip content={<CustomTooltip />} />
                  <Bar dataKey="avg" name="Avg Salary" fill="var(--accent)" radius={[0, 4, 4, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Avg salary by job title */}
          <div className="card">
            <div className="card-header">
              <h3>Avg Salary by Job Title</h3>
              <select
                className="form-control"
                style={{ width: "auto", padding: "4px 10px", fontSize: 12 }}
                value={selectedCountry}
                onChange={(e) => setSelectedCountry(e.target.value)}
              >
                <option value="">All Countries</option>
                {countries.map((c) => <option key={c.country}>{c.country}</option>)}
              </select>
            </div>
            <div className="card-body" style={{ height: 340 }}>
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={jobTitleData} layout="vertical" margin={{ left: 120, right: 20 }}>
                  <XAxis type="number" tickFormatter={(v) => `$${(v / 1000).toFixed(0)}k`} tick={{ fill: "var(--text-2)", fontSize: 11 }} />
                  <YAxis type="category" dataKey="name" tick={{ fill: "var(--text-2)", fontSize: 10 }} width={120} />
                  <Tooltip content={<CustomTooltip />} />
                  <Bar dataKey="avg" name="Avg Salary" fill="var(--warning)" radius={[0, 4, 4, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>

        {/* Department table */}
        <div className="card">
          <div className="card-header"><h3>Salary by Department</h3></div>
          <div className="table-wrapper">
            <table>
              <thead>
                <tr>
                  <th>Department</th>
                  <th>Employees</th>
                  <th>Min Salary</th>
                  <th>Avg Salary</th>
                  <th>Max Salary</th>
                </tr>
              </thead>
              <tbody>
                {departments.map((d) => (
                  <tr key={d.department}>
                    <td><span className="badge badge-primary">{d.department}</span></td>
                    <td><span className="badge badge-gray">{d.total_employees.toLocaleString()}</span></td>
                    <td className="text-muted">{fmt(d.min_salary)}</td>
                    <td className="salary-cell salary-positive">{fmt(d.avg_salary)}</td>
                    <td style={{ color: "var(--warning)", fontWeight: 600 }}>{fmt(d.max_salary)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </>
  );
}

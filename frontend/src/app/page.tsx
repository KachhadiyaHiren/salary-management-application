"use client";
import { useEffect, useState } from "react";
import { Users, Globe, Briefcase, DollarSign, TrendingUp, Building2 } from "lucide-react";
import { getOrgSummary, getTopEarners, OrgSummary, TopEarner } from "@/lib/api";

const fmt = (n: number) =>
  new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 }).format(n);

const fmtNum = (n: number) => new Intl.NumberFormat("en-US").format(n);

export default function DashboardPage() {
  const [summary, setSummary] = useState<OrgSummary | null>(null);
  const [topEarners, setTopEarners] = useState<TopEarner[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([getOrgSummary(), getTopEarners(8)])
      .then(([s, t]) => { setSummary(s); setTopEarners(t); })
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="loading"><div className="spinner" /></div>;

  const stats = summary
    ? [
        { label: "Total Employees", value: fmtNum(summary.total_employees), icon: Users, color: "primary" },
        { label: "Avg Salary", value: fmt(summary.avg_salary), icon: TrendingUp, color: "accent" },
        { label: "Total Payroll", value: fmt(summary.total_payroll), icon: DollarSign, color: "warning" },
        { label: "Countries", value: fmtNum(summary.countries_count), icon: Globe, color: "primary" },
        { label: "Departments", value: fmtNum(summary.departments_count), icon: Building2, color: "accent" },
        { label: "Job Titles", value: fmtNum(summary.job_titles_count), icon: Briefcase, color: "warning" },
      ]
    : [];

  return (
    <>
      <div className="page-header">
        <h2>Dashboard</h2>
        <p>Organisation-wide overview and key HR metrics</p>
      </div>
      <div className="page-content">
        <div className="stat-grid">
          {stats.map(({ label, value, icon: Icon, color }) => (
            <div key={label} className="stat-card">
              <div className={`stat-card-glow ${color}`} />
              <div className="stat-label">{label}</div>
              <div className={`stat-value ${color}`}>{value}</div>
              <Icon size={20} style={{ position: "absolute", top: 20, right: 20, opacity: 0.3, color: `var(--${color})` }} />
            </div>
          ))}
        </div>

        {summary && (
          <div className="card mb-4" style={{ marginBottom: 20 }}>
            <div className="card-header"><h3>Salary Range Overview</h3></div>
            <div className="card-body">
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 24 }}>
                {[
                  { label: "Minimum Salary", value: fmt(summary.min_salary), color: "var(--danger)" },
                  { label: "Average Salary", value: fmt(summary.avg_salary), color: "var(--primary)" },
                  { label: "Maximum Salary", value: fmt(summary.max_salary), color: "var(--accent)" },
                ].map(({ label, value, color }) => (
                  <div key={label} style={{ textAlign: "center", padding: "16px", background: "var(--surface-2)", borderRadius: "var(--radius-sm)", border: "1px solid var(--border)" }}>
                    <div className="stat-label">{label}</div>
                    <div style={{ fontSize: 22, fontWeight: 700, color }}>{value}</div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        <div className="card">
          <div className="card-header">
            <h3>Top Earners</h3>
            <span className="badge badge-primary">Top 8</span>
          </div>
          <div className="table-wrapper">
            <table>
              <thead>
                <tr>
                  <th>#</th>
                  <th>Name</th>
                  <th>Job Title</th>
                  <th>Department</th>
                  <th>Country</th>
                  <th>Salary</th>
                </tr>
              </thead>
              <tbody>
                {topEarners.map((e, i) => (
                  <tr key={e.id}>
                    <td><span className="badge badge-gray">{i + 1}</span></td>
                    <td className="font-semibold">{e.full_name}</td>
                    <td className="text-muted">{e.job_title}</td>
                    <td><span className="badge badge-accent">{e.department}</span></td>
                    <td className="text-muted">{e.country}</td>
                    <td className="salary-cell salary-positive">{fmt(e.salary)}</td>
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

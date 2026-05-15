"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { LayoutDashboard, Users, BarChart3 } from "lucide-react";

const navItems = [
  { href: "/", label: "Dashboard", icon: LayoutDashboard },
  { href: "/employees", label: "Employees", icon: Users },
  { href: "/insights", label: "Insights", icon: BarChart3 },
];

export default function Sidebar() {
  const pathname = usePathname();
  return (
    <nav className="sidebar">
      <div className="sidebar-logo">
        <h1>SalaryIQ</h1>
        <p>HR Management Platform</p>
      </div>
      <div className="sidebar-nav">
        {navItems.map(({ href, label, icon: Icon }) => (
          <Link
            key={href}
            href={href}
            className={`nav-item ${pathname === href ? "active" : ""}`}
          >
            <Icon />
            {label}
          </Link>
        ))}
      </div>
      <div style={{ padding: "16px 24px", borderTop: "1px solid var(--border)" }}>
        <p style={{ fontSize: 11, color: "var(--text-3)" }}>SalaryIQ v1.0</p>
        <p style={{ fontSize: 11, color: "var(--text-3)" }}>© 2024 Incubyte Assessment</p>
      </div>
    </nav>
  );
}

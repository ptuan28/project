import React from "react";
import { AlertCircle, CheckCircle2, Info, Loader2 } from "lucide-react";

export const PageHeader: React.FC<{
  title: string;
  subtitle?: string;
  action?: React.ReactNode;
}> = ({ title, subtitle, action }) => (
  <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 mb-6">
    <div>
      <h1 className="text-2xl font-bold text-slate-900 tracking-tight">{title}</h1>
      {subtitle && <p className="text-sm text-slate-500 mt-1">{subtitle}</p>}
    </div>
    {action && <div className="flex items-center gap-2 shrink-0">{action}</div>}
  </div>
);

export const StatCard: React.FC<{
  label: string;
  value: string | number;
  hint?: string;
  icon?: React.ReactNode;
  accent?: "blue" | "emerald" | "amber" | "rose" | "indigo";
}> = ({ label, value, hint, icon, accent = "blue" }) => {
  const accents: Record<string, string> = {
    blue: "bg-blue-50 text-blue-600",
    emerald: "bg-emerald-50 text-emerald-600",
    amber: "bg-amber-50 text-amber-600",
    rose: "bg-rose-50 text-rose-600",
    indigo: "bg-indigo-50 text-indigo-600",
  };
  return (
    <div className="card p-5 flex items-start justify-between gap-3">
      <div>
        <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">{label}</p>
        <p className="text-2xl font-bold text-slate-900 mt-1">{value}</p>
        {hint && <p className="text-xs text-slate-500 mt-1">{hint}</p>}
      </div>
      {icon && <div className={`p-2.5 rounded-lg ${accents[accent]}`}>{icon}</div>}
    </div>
  );
};

export const Badge: React.FC<{
  children: React.ReactNode;
  variant?: "blue" | "green" | "amber" | "red" | "slate" | "indigo";
}> = ({ children, variant = "slate" }) => {
  const styles: Record<string, string> = {
    blue: "bg-blue-50 text-blue-700 border-blue-200",
    green: "bg-emerald-50 text-emerald-700 border-emerald-200",
    amber: "bg-amber-50 text-amber-700 border-amber-200",
    red: "bg-rose-50 text-rose-700 border-rose-200",
    slate: "bg-slate-100 text-slate-700 border-slate-200",
    indigo: "bg-indigo-50 text-indigo-700 border-indigo-200",
  };
  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${styles[variant]}`}>
      {children}
    </span>
  );
};

export const Alert: React.FC<{
  type?: "error" | "success" | "info";
  message: string;
}> = ({ type = "info", message }) => {
  const styles = {
    error: "bg-rose-50 border-rose-200 text-rose-800",
    success: "bg-emerald-50 border-emerald-200 text-emerald-800",
    info: "bg-blue-50 border-blue-200 text-blue-800",
  };
  const Icon = type === "error" ? AlertCircle : type === "success" ? CheckCircle2 : Info;
  return (
    <div className={`flex items-start gap-2.5 p-3.5 rounded-lg border text-sm mb-4 ${styles[type]}`}>
      <Icon className="w-4 h-4 mt-0.5 shrink-0" />
      <span>{message}</span>
    </div>
  );
};

export const LoadingState: React.FC<{ label?: string }> = ({ label = "Đang tải dữ liệu..." }) => (
  <div className="flex items-center justify-center py-12 text-slate-500 gap-2 text-sm">
    <Loader2 className="w-4 h-4 animate-spin" />
    <span>{label}</span>
  </div>
);

export const EmptyState: React.FC<{ title: string; description?: string }> = ({ title, description }) => (
  <div className="text-center py-12 px-4 text-slate-500">
    <p className="text-sm font-medium text-slate-700">{title}</p>
    {description && <p className="text-xs mt-1">{description}</p>}
  </div>
);

export function algoLabel(key: string): string {
  const map: Record<string, string> = {
    gale_shapley: "Gale–Shapley (T1 · 1–1)",
    hopcroft_karp: "Hopcroft–Karp (T2 · Max Card)",
    hungarian: "Hungarian (T3 · Max Weight)",
    hospital_residents: "Hospital/Residents (T5 · Stable)",
    diversity_milp: "HiGHS MILP (F6 · Diversity)",
    irving_roommates: "Irving Roommates (T7)",
    dorm_grouping: "Dorm Group Partition (2/4/6)",
  };
  return map[key] || key;
}

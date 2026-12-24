import React, { useState } from "react";
import { Link, NavLink, useNavigate } from "react-router-dom";
import {
  BarChart3,
  Briefcase,
  Building2,
  ClipboardList,
  Cpu,
  GitCompare,
  Home,
  LayoutDashboard,
  LogOut,
  Menu,
  ShieldCheck,
  UserCheck,
  Users,
  X,
} from "lucide-react";
import { useAuth } from "../context/AuthContext";

interface NavItem {
  to: string;
  label: string;
  icon: React.ReactNode;
  end?: boolean;
}

const navByRole: Record<string, NavItem[]> = {
  admin: [
    { to: "/admin", label: "Tổng quan", icon: <LayoutDashboard className="w-4 h-4" />, end: true },
    { to: "/admin/students", label: "Sinh viên", icon: <Users className="w-4 h-4" /> },
    { to: "/admin/companies", label: "Doanh nghiệp & Ngành", icon: <Building2 className="w-4 h-4" /> },
    { to: "/admin/internships", label: "Kỳ & Vị trí thực tập", icon: <Briefcase className="w-4 h-4" /> },
    { to: "/admin/matching", label: "Chạy & So sánh Matching", icon: <GitCompare className="w-4 h-4" /> },
    { to: "/admin/algorithms", label: "Phòng lab T1–T7", icon: <Cpu className="w-4 h-4" /> },
    { to: "/admin/dorm", label: "Ký túc xá & Phân phòng", icon: <Home className="w-4 h-4" /> },
    { to: "/admin/reports", label: "Thống kê & Báo cáo", icon: <BarChart3 className="w-4 h-4" /> },
  ],
  student: [
    { to: "/student", label: "Tổng quan", icon: <LayoutDashboard className="w-4 h-4" />, end: true },
    { to: "/student/profile", label: "Hồ sơ cá nhân", icon: <UserCheck className="w-4 h-4" /> },
    { to: "/student/positions", label: "Vị trí thực tập", icon: <Briefcase className="w-4 h-4" /> },
    { to: "/student/preferences", label: "Nguyện vọng thực tập", icon: <ClipboardList className="w-4 h-4" /> },
    { to: "/student/results", label: "Kết quả thực tập", icon: <ShieldCheck className="w-4 h-4" /> },
    { to: "/student/dorm", label: "Ký túc xá & Bạn cùng phòng", icon: <Home className="w-4 h-4" /> },
  ],
  company: [
    { to: "/company", label: "Tổng quan", icon: <LayoutDashboard className="w-4 h-4" />, end: true },
    { to: "/company/profile", label: "Hồ sơ doanh nghiệp", icon: <Building2 className="w-4 h-4" /> },
    { to: "/company/positions", label: "Quản lý vị trí", icon: <Briefcase className="w-4 h-4" /> },
    { to: "/company/candidates", label: "Ứng viên & Xếp hạng", icon: <Users className="w-4 h-4" /> },
    { to: "/company/results", label: "Kết quả ghép", icon: <ShieldCheck className="w-4 h-4" /> },
  ],
};

export const DashboardLayout: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const items = user ? navByRole[user.role] || [] : [];
  const roleLabel = user?.role === "admin" ? "Quản trị viên" : user?.role === "student" ? "Sinh viên" : "Doanh nghiệp";

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  return (
    <div className="min-h-screen flex bg-slate-50">
      {/* Mobile backdrop */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 bg-slate-900/40 z-30 lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Sidebar */}
      <aside
        className={`fixed lg:static inset-y-0 left-0 z-40 w-64 bg-white border-r border-slate-200 flex flex-col transition-transform lg:translate-x-0 ${
          sidebarOpen ? "translate-x-0" : "-translate-x-full"
        }`}
      >
        <div className="h-16 px-5 border-b border-slate-200 flex items-center justify-between">
          <Link to="/" className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-lg bg-brand-600 text-white flex items-center justify-center font-extrabold text-sm">
              M
            </div>
            <div>
              <span className="font-bold text-slate-900 text-base tracking-tight">MatchHub</span>
              <span className="block text-[10px] font-medium text-slate-500 -mt-0.5">Toán rời rạc · Đề tài 23</span>
            </div>
          </Link>
          <button className="lg:hidden p-1 text-slate-500" onClick={() => setSidebarOpen(false)}>
            <X className="w-5 h-5" />
          </button>
        </div>

        <nav className="flex-1 p-3 space-y-1 overflow-y-auto">
          {items.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.end}
              onClick={() => setSidebarOpen(false)}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                  isActive
                    ? "bg-brand-50 text-brand-700"
                    : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
                }`
              }
            >
              {item.icon}
              <span>{item.label}</span>
            </NavLink>
          ))}
        </nav>

        <div className="p-4 border-t border-slate-200">
          <div className="mb-3 px-2">
            <p className="text-xs font-semibold text-slate-900 truncate">{user?.student?.full_name || user?.email}</p>
            <p className="text-[11px] text-slate-500">{roleLabel}</p>
          </div>
          <button
            onClick={handleLogout}
            className="w-full flex items-center justify-center gap-2 px-3 py-2 rounded-lg border border-slate-200 text-sm font-medium text-slate-700 hover:bg-slate-50"
          >
            <LogOut className="w-4 h-4" />
            <span>Đăng xuất</span>
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0">
        <header className="h-16 bg-white border-b border-slate-200 px-4 lg:px-8 flex items-center justify-between lg:justify-end">
          <button
            className="lg:hidden p-2 rounded-lg text-slate-600 hover:bg-slate-100"
            onClick={() => setSidebarOpen(true)}
          >
            <Menu className="w-5 h-5" />
          </button>
          <div className="flex items-center gap-3 text-xs text-slate-500">
            <span className="px-2.5 py-1 rounded-full bg-amber-50 text-amber-700 border border-amber-200 font-medium">
              Môi trường có dữ liệu DEMO
            </span>
          </div>
        </header>

        <main className="flex-1 p-4 lg:p-8 max-w-7xl w-full mx-auto">{children}</main>
      </div>
    </div>
  );
};

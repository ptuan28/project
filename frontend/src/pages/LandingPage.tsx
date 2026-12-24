import React from "react";
import { Link } from "react-router-dom";
import { ArrowRight, Briefcase, Cpu, GitCompare, Home, ShieldCheck, Sparkles } from "lucide-react";

const features = [
  {
    icon: <Briefcase className="w-5 h-5 text-blue-600" />,
    title: "Ghép thực tập nhiều-một (HR)",
    desc: "Quản lý nguyện vọng sinh viên & doanh nghiệp theo hạn chót, hỗ trợ chỉ tiêu quota và ràng buộc đa dạng ngành học.",
  },
  {
    icon: <GitCompare className="w-5 h-5 text-emerald-600" />,
    title: "So sánh 3 mục tiêu tối ưu",
    desc: "Phân biệt rõ ràng giữa Tối đa số lượng (Hopcroft–Karp), Tối đa trọng số (Hungarian) và Ổn định (Gale–Shapley / HR).",
  },
  {
    icon: <Home className="w-5 h-5 text-indigo-600" />,
    title: "Phân phòng ký túc xá 2 / 4 / 6",
    desc: "Kiểm tra chính sách giới tính, sức chứa phòng, nguyện vọng tương hỗ (A→B và B→A) và quy tắc clique nhóm 4/6.",
  },
  {
    icon: <Cpu className="w-5 h-5 text-amber-600" />,
    title: "Hệ thống thuật toán T1–T7 & HiGHS",
    desc: "Cài đặt độc lập Gale–Shapley, Hopcroft–Karp, Hungarian, Manipulation, HR, Rotations, Irving Roommates & HiGHS MILP.",
  },
  {
    icon: <ShieldCheck className="w-5 h-5 text-rose-600" />,
    title: "Giải thích kết quả minh bạch",
    desc: "Truy vết lý do chính xác vì sao sinh viên chưa nhận được nguyện vọng cao hơn và liệt kê toàn bộ cặp chặn (blocking pairs).",
  },
  {
    icon: <Sparkles className="w-5 h-5 text-cyan-600" />,
    title: "Phân quyền chặt chẽ theo vai trò",
    desc: "Tách biệt dashboard Quản trị viên, Sinh viên và Doanh nghiệp; kiểm tra quyền truy cập trực tiếp tại Backend FastAPI.",
  },
];

export const LandingPage: React.FC = () => (
  <div className="min-h-screen bg-white">
    <header className="border-b border-slate-200 bg-white/90 backdrop-blur sticky top-0 z-20">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        <div className="flex items-center gap-2.5">
          <div className="w-9 h-9 rounded-lg bg-brand-600 text-white flex items-center justify-center font-extrabold">
            M
          </div>
          <span className="font-bold text-slate-900 text-lg tracking-tight">MatchHub</span>
        </div>
        <div className="flex items-center gap-3">
          <Link to="/login" className="btn-secondary">Đăng nhập</Link>
          <Link to="/register" className="btn-primary">Đăng ký sinh viên</Link>
        </div>
      </div>
    </header>

    <section className="relative overflow-hidden bg-gradient-to-b from-brand-50/70 via-white to-white py-20 lg:py-28">
      <div className="max-w-5xl mx-auto px-4 sm:px-6 text-center">
        <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-brand-100 text-brand-800 text-xs font-semibold mb-6">
          Đề tài 23 · Toán rời rạc · ĐHQGHN
        </span>
        <h1 className="text-4xl sm:text-5xl font-extrabold text-slate-900 tracking-tight leading-tight">
          Nền tảng ghép cặp thực tập & phân phòng ký túc xá tối ưu
        </h1>
        <p className="mt-5 text-lg text-slate-600 max-w-2xl mx-auto">
          MatchHub kết hợp lý thuyết đồ thị hai phía, ghép cặp ổn định (T1–T7) và quy hoạch nguyên HiGHS
          để phân bổ công bằng, minh bạch và có thể kiểm chứng toán học.
        </p>
        <div className="mt-8 flex flex-wrap justify-center gap-4">
          <Link to="/login" className="btn-primary px-6 py-3 text-base">
            Bắt đầu ngay <ArrowRight className="w-4 h-4" />
          </Link>
          <Link to="/register" className="btn-secondary px-6 py-3 text-base">
            Tạo tài khoản sinh viên
          </Link>
        </div>
      </div>
    </section>

    <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
      <div className="text-center mb-12">
        <h2 className="text-2xl sm:text-3xl font-bold text-slate-900">Tính năng & Cơ sở toán học</h2>
        <p className="text-slate-500 mt-2">Đầy đủ nghiệp vụ đại học cùng bộ kiểm thử tính đúng đắn thuật toán.</p>
      </div>
      <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-6">
        {features.map((f) => (
          <div key={f.title} className="card p-6 hover:border-brand-300 transition-colors">
            <div className="w-10 h-10 rounded-lg bg-slate-50 border border-slate-200 flex items-center justify-center mb-4">
              {f.icon}
            </div>
            <h3 className="font-semibold text-slate-900 text-base">{f.title}</h3>
            <p className="text-sm text-slate-600 mt-2 leading-relaxed">{f.desc}</p>
          </div>
        ))}
      </div>
    </section>

    <section className="bg-slate-900 text-slate-200 py-12">
      <div className="max-w-5xl mx-auto px-4 text-center">
        <h3 className="text-lg font-semibold text-white">Tài khoản DEMO nhanh</h3>
        <div className="mt-4 grid sm:grid-cols-3 gap-4 text-sm">
          <div className="bg-slate-800 rounded-lg p-4 border border-slate-700">
            <p className="font-semibold text-brand-200">Quản trị viên (Admin)</p>
            <p className="mt-1 font-mono text-xs">admin@matchhub.edu.vn</p>
            <p className="font-mono text-xs text-slate-400">Admin@123</p>
          </div>
          <div className="bg-slate-800 rounded-lg p-4 border border-slate-700">
            <p className="font-semibold text-emerald-300">Sinh viên (Student)</p>
            <p className="mt-1 font-mono text-xs">student1@matchhub.edu.vn</p>
            <p className="font-mono text-xs text-slate-400">Student@123</p>
          </div>
          <div className="bg-slate-800 rounded-lg p-4 border border-slate-700">
            <p className="font-semibold text-amber-300">Doanh nghiệp (Company)</p>
            <p className="mt-1 font-mono text-xs">hr@vng.demo</p>
            <p className="font-mono text-xs text-slate-400">Company@123</p>
          </div>
        </div>
      </div>
    </section>

    <footer className="border-t border-slate-200 py-6 text-center text-xs text-slate-500">
      MatchHub · React + TypeScript + FastAPI + PostgreSQL/SQLite + HiGHS · 2026
    </footer>
  </div>
);

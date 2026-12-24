import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { getErrorMessage } from "../services/api";
import { Alert } from "../components/UI";

export const LoginPage: React.FC = () => {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      const user = await login(email, password);
      const dest = user.role === "admin" ? "/admin" : user.role === "student" ? "/student" : "/company";
      navigate(dest);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setSubmitting(false);
    }
  };

  const quickFill = (e: string, p: string) => {
    setEmail(e);
    setPassword(p);
  };

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col justify-center items-center p-4">
      <div className="w-full max-w-md card p-8">
        <Link to="/" className="flex items-center justify-center gap-2 mb-6">
          <div className="w-9 h-9 rounded-lg bg-brand-600 text-white flex items-center justify-center font-extrabold">
            M
          </div>
          <span className="text-xl font-bold text-slate-900">MatchHub</span>
        </Link>
        <h1 className="text-xl font-bold text-center text-slate-900">Đăng nhập hệ thống</h1>
        <p className="text-sm text-center text-slate-500 mt-1 mb-6">
          Truy cập cổng quản trị, sinh viên hoặc doanh nghiệp
        </p>

        {error && <Alert type="error" message={error} />}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="label">Email</label>
            <input
              type="email"
              required
              className="input"
              placeholder="name@matchhub.edu.vn"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
          </div>
          <div>
            <label className="label">Mật khẩu</label>
            <input
              type="password"
              required
              className="input"
              placeholder="••••••••"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
            />
          </div>
          <button type="submit" disabled={submitting} className="btn-primary w-full py-2.5">
            {submitting ? "Đang đăng nhập..." : "Đăng nhập"}
          </button>
        </form>

        <div className="mt-6 pt-5 border-t border-slate-200">
          <p className="text-xs font-semibold text-slate-500 uppercase text-center mb-3">
            Chọn nhanh tài khoản DEMO
          </p>
          <div className="grid grid-cols-3 gap-2">
            <button type="button" onClick={() => quickFill("admin@matchhub.edu.vn", "Admin@123")} className="btn-secondary text-xs py-1.5">
              Admin
            </button>
            <button type="button" onClick={() => quickFill("student1@matchhub.edu.vn", "Student@123")} className="btn-secondary text-xs py-1.5">
              Sinh viên
            </button>
            <button type="button" onClick={() => quickFill("hr@vng.demo", "Company@123")} className="btn-secondary text-xs py-1.5">
              Doanh nghiệp
            </button>
          </div>
        </div>

        <p className="text-xs text-center text-slate-500 mt-6">
          Chưa có tài khoản sinh viên?{" "}
          <Link to="/register" className="text-brand-600 font-semibold hover:underline">
            Đăng ký ngay
          </Link>
        </p>
      </div>
    </div>
  );
};

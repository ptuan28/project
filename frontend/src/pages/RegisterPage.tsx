import React, { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { api, getErrorMessage } from "../services/api";
import type { Department } from "../types";
import { Alert } from "../components/UI";

export const RegisterPage: React.FC = () => {
  const { registerStudent } = useAuth();
  const navigate = useNavigate();
  const [departments, setDepartments] = useState<Department[]>([]);
  const [form, setForm] = useState({
    email: "",
    password: "",
    student_code: "",
    full_name: "",
    gender: "male",
    department_id: "",
    gpa: "3.2",
  });
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    api.get("/departments").then((r) => setDepartments(r.data)).catch(() => {});
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      await registerStudent({
        email: form.email,
        password: form.password,
        student_code: form.student_code,
        full_name: form.full_name,
        gender: form.gender,
        department_id: form.department_id ? Number(form.department_id) : null,
        gpa: Number(form.gpa),
      });
      navigate("/student");
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col justify-center items-center p-4">
      <div className="w-full max-w-lg card p-8">
        <Link to="/" className="flex items-center justify-center gap-2 mb-5">
          <div className="w-9 h-9 rounded-lg bg-brand-600 text-white flex items-center justify-center font-extrabold">
            M
          </div>
          <span className="text-xl font-bold text-slate-900">MatchHub</span>
        </Link>
        <h1 className="text-xl font-bold text-center text-slate-900 mb-6">Đăng ký tài khoản Sinh viên</h1>

        {error && <Alert type="error" message={error} />}

        <form onSubmit={handleSubmit} className="grid sm:grid-cols-2 gap-4">
          <div className="sm:col-span-2">
            <label className="label">Họ và tên</label>
            <input required className="input" value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} />
          </div>
          <div>
            <label className="label">Mã sinh viên</label>
            <input required className="input" placeholder="SV2026xxx" value={form.student_code} onChange={(e) => setForm({ ...form, student_code: e.target.value })} />
          </div>
          <div>
            <label className="label">Giới tính</label>
            <select className="input" value={form.gender} onChange={(e) => setForm({ ...form, gender: e.target.value })}>
              <option value="male">Nam</option>
              <option value="female">Nữ</option>
              <option value="other">Khác</option>
            </select>
          </div>
          <div className="sm:col-span-2">
            <label className="label">Email</label>
            <input type="email" required className="input" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
          </div>
          <div>
            <label className="label">Mật khẩu (≥ 6 ký tự)</label>
            <input type="password" minLength={6} required className="input" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} />
          </div>
          <div>
            <label className="label">GPA (0.0 – 4.0)</label>
            <input type="number" step="0.01" min="0" max="4" className="input" value={form.gpa} onChange={(e) => setForm({ ...form, gpa: e.target.value })} />
          </div>
          <div className="sm:col-span-2">
            <label className="label">Ngành học</label>
            <select className="input" value={form.department_id} onChange={(e) => setForm({ ...form, department_id: e.target.value })}>
              <option value="">-- Chọn ngành học --</option>
              {departments.map((d) => (
                <option key={d.id} value={d.id}>
                  {d.code} – {d.name}
                </option>
              ))}
            </select>
          </div>
          <div className="sm:col-span-2">
            <button type="submit" disabled={submitting} className="btn-primary w-full py-2.5">
              {submitting ? "Đang tạo tài khoản..." : "Tạo tài khoản"}
            </button>
          </div>
        </form>

        <p className="text-xs text-center text-slate-500 mt-5">
          Đã có tài khoản?{" "}
          <Link to="/login" className="text-brand-600 font-semibold hover:underline">
            Đăng nhập
          </Link>
        </p>
      </div>
    </div>
  );
};

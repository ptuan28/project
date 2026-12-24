import React, { useEffect, useState } from "react";
import { Plus, Trash2 } from "lucide-react";
import { api, getErrorMessage } from "../../services/api";
import type { Department, Student } from "../../types";
import { Alert, Badge, LoadingState, PageHeader } from "../../components/UI";

export const AdminStudentsPage: React.FC = () => {
  const [students, setStudents] = useState<Student[]>([]);
  const [departments, setDepartments] = useState<Department[]>([]);
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [msg, setMsg] = useState<{ type: "success" | "error"; text: string } | null>(null);
  const [form, setForm] = useState({
    email: "",
    student_code: "",
    full_name: "",
    gender: "male",
    department_id: "",
    gpa: "3.5",
    skills: "",
  });

  const load = async () => {
    setLoading(true);
    try {
      const [sRes, dRes] = await Promise.all([
        api.get("/students", { params: search ? { search } : {} }),
        api.get("/departments"),
      ]);
      setStudents(sRes.data);
      setDepartments(dRes.data);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, [search]);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    setMsg(null);
    try {
      await api.post("/students", {
        ...form,
        department_id: form.department_id ? Number(form.department_id) : null,
        gpa: Number(form.gpa),
      });
      setShowForm(false);
      setForm({ email: "", student_code: "", full_name: "", gender: "male", department_id: "", gpa: "3.5", skills: "" });
      setMsg({ type: "success", text: "Đã thêm sinh viên mới thành công." });
      load();
    } catch (err) {
      setMsg({ type: "error", text: getErrorMessage(err) });
    }
  };

  const handleDelete = async (id: number) => {
    if (!window.confirm("Xóa sinh viên này và tài khoản liên kết?")) return;
    try {
      await api.delete(`/students/${id}`);
      load();
    } catch (err) {
      setMsg({ type: "error", text: getErrorMessage(err) });
    }
  };

  return (
    <div>
      <PageHeader
        title="Quản lý sinh viên"
        subtitle="Thêm, tìm kiếm và theo dõi hồ sơ sinh viên tham gia ghép thực tập và ký túc xá."
        action={
          <button className="btn-primary" onClick={() => setShowForm(!showForm)}>
            <Plus className="w-4 h-4" /> Thêm sinh viên
          </button>
        }
      />
      {msg && <Alert type={msg.type} message={msg.text} />}

      {showForm && (
        <form onSubmit={handleCreate} className="card p-5 mb-6 grid sm:grid-cols-3 gap-4">
          <div>
            <label className="label">Mã SV</label>
            <input required className="input" value={form.student_code} onChange={(e) => setForm({ ...form, student_code: e.target.value })} />
          </div>
          <div>
            <label className="label">Họ và tên</label>
            <input required className="input" value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} />
          </div>
          <div>
            <label className="label">Email</label>
            <input type="email" required className="input" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
          </div>
          <div>
            <label className="label">Giới tính</label>
            <select className="input" value={form.gender} onChange={(e) => setForm({ ...form, gender: e.target.value })}>
              <option value="male">Nam</option>
              <option value="female">Nữ</option>
              <option value="other">Khác</option>
            </select>
          </div>
          <div>
            <label className="label">Ngành học</label>
            <select className="input" value={form.department_id} onChange={(e) => setForm({ ...form, department_id: e.target.value })}>
              <option value="">-- Chọn ngành --</option>
              {departments.map((d) => (
                <option key={d.id} value={d.id}>{d.code} – {d.name}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="label">GPA</label>
            <input type="number" step="0.01" min="0" max="4" className="input" value={form.gpa} onChange={(e) => setForm({ ...form, gpa: e.target.value })} />
          </div>
          <div className="sm:col-span-2">
            <label className="label">Kỹ năng</label>
            <input className="input" placeholder="Python, React, SQL..." value={form.skills} onChange={(e) => setForm({ ...form, skills: e.target.value })} />
          </div>
          <div className="flex items-end gap-2">
            <button type="submit" className="btn-primary">Lưu</button>
            <button type="button" className="btn-secondary" onClick={() => setShowForm(false)}>Hủy</button>
          </div>
        </form>
      )}

      <div className="card overflow-hidden">
        <div className="p-4 border-b border-slate-200 flex items-center justify-between gap-3">
          <input
            className="input max-w-xs"
            placeholder="Tìm theo tên hoặc mã SV..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
          <span className="text-xs text-slate-500">Tổng: {students.length} sinh viên</span>
        </div>
        {loading ? (
          <LoadingState />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr>
                  <th className="th">Mã SV</th>
                  <th className="th">Họ tên</th>
                  <th className="th">Email</th>
                  <th className="th">Ngành</th>
                  <th className="th">Giới tính</th>
                  <th className="th">GPA</th>
                  <th className="th">Thao tác</th>
                </tr>
              </thead>
              <tbody>
                {students.map((s) => (
                  <tr key={s.id} className="hover:bg-slate-50">
                    <td className="td font-mono text-xs">{s.student_code}</td>
                    <td className="td font-medium text-slate-900">{s.full_name}</td>
                    <td className="td text-slate-500">{s.email}</td>
                    <td className="td"><Badge variant="blue">{s.department_code || "N/A"}</Badge></td>
                    <td className="td">{s.gender === "male" ? "Nam" : s.gender === "female" ? "Nữ" : "Khác"}</td>
                    <td className="td font-semibold">{s.gpa.toFixed(2)}</td>
                    <td className="td">
                      <button onClick={() => handleDelete(s.id)} className="btn-danger text-xs">
                        <Trash2 className="w-3.5 h-3.5" /> Xóa
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
};

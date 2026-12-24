import React, { useEffect, useState } from "react";
import { useAuth } from "../../context/AuthContext";
import { api, getErrorMessage } from "../../services/api";
import { Alert, PageHeader } from "../../components/UI";

export const StudentProfilePage: React.FC = () => {
  const { user, refreshMe } = useAuth();
  const [form, setForm] = useState({
    full_name: "",
    gender: "male",
    gpa: "3.0",
    skills: "",
    phone: "",
    bio: "",
  });
  const [msg, setMsg] = useState<{ type: "success" | "error"; text: string } | null>(null);

  useEffect(() => {
    if (user?.student) {
      setForm({
        full_name: user.student.full_name || "",
        gender: user.student.gender || "male",
        gpa: String(user.student.gpa ?? 3.0),
        skills: user.student.skills || "",
        phone: user.student.phone || "",
        bio: user.student.bio || "",
      });
    }
  }, [user]);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!user?.student) return;
    setMsg(null);
    try {
      await api.put(`/students/${user.student.id}`, {
        ...form,
        gpa: Number(form.gpa),
      });
      await refreshMe();
      setMsg({ type: "success", text: "Đã cập nhật hồ sơ cá nhân thành công." });
    } catch (err) {
      setMsg({ type: "error", text: getErrorMessage(err) });
    }
  };

  return (
    <div className="max-w-2xl">
      <PageHeader title="Hồ sơ cá nhân" subtitle="Cập nhật thông tin để doanh nghiệp xem xét khi xếp hạng ứng viên." />
      {msg && <Alert type={msg.type} message={msg.text} />}
      <form onSubmit={handleSave} className="card p-6 space-y-4">
        <div>
          <label className="label">Họ và tên</label>
          <input required className="input" value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} />
        </div>
        <div className="grid sm:grid-cols-3 gap-4">
          <div>
            <label className="label">Giới tính</label>
            <select className="input" value={form.gender} onChange={(e) => setForm({ ...form, gender: e.target.value })}>
              <option value="male">Nam</option>
              <option value="female">Nữ</option>
              <option value="other">Khác</option>
            </select>
          </div>
          <div>
            <label className="label">GPA (0.0 – 4.0)</label>
            <input type="number" step="0.01" min="0" max="4" className="input" value={form.gpa} onChange={(e) => setForm({ ...form, gpa: e.target.value })} />
          </div>
          <div>
            <label className="label">Số điện thoại</label>
            <input className="input" value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} />
          </div>
        </div>
        <div>
          <label className="label">Kỹ năng</label>
          <input className="input" placeholder="Python, React, SQL..." value={form.skills} onChange={(e) => setForm({ ...form, skills: e.target.value })} />
        </div>
        <div>
          <label className="label">Giới thiệu bản thân</label>
          <textarea rows={3} className="input" value={form.bio} onChange={(e) => setForm({ ...form, bio: e.target.value })} />
        </div>
        <button type="submit" className="btn-primary">Lưu thay đổi</button>
      </form>
    </div>
  );
};

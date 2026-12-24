import React, { useEffect, useState } from "react";
import { useAuth } from "../../context/AuthContext";
import { api, getErrorMessage } from "../../services/api";
import { Alert, PageHeader } from "../../components/UI";

export const CompanyProfilePage: React.FC = () => {
  const { user } = useAuth();
  const [form, setForm] = useState({ name: "", description: "", address: "", website: "" });
  const [msg, setMsg] = useState<{ type: "success" | "error"; text: string } | null>(null);

  useEffect(() => {
    api.get("/companies").then((r) => {
      const me = r.data.find((c: any) => c.id === user?.company_id);
      if (me) setForm({ name: me.name || "", description: me.description || "", address: me.address || "", website: me.website || "" });
    });
  }, [user]);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!user?.company_id) return;
    try {
      await api.put(`/companies/${user.company_id}`, form);
      setMsg({ type: "success", text: "Đã cập nhật hồ sơ doanh nghiệp." });
    } catch (err) {
      setMsg({ type: "error", text: getErrorMessage(err) });
    }
  };

  return (
    <div className="max-w-2xl">
      <PageHeader title="Hồ sơ doanh nghiệp" />
      {msg && <Alert type={msg.type} message={msg.text} />}
      <form onSubmit={handleSave} className="card p-6 space-y-4">
        <div><label className="label">Tên doanh nghiệp</label><input className="input" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} /></div>
        <div><label className="label">Địa chỉ</label><input className="input" value={form.address} onChange={(e) => setForm({ ...form, address: e.target.value })} /></div>
        <div><label className="label">Website</label><input className="input" value={form.website} onChange={(e) => setForm({ ...form, website: e.target.value })} /></div>
        <div><label className="label">Mô tả</label><textarea rows={3} className="input" value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} /></div>
        <button type="submit" className="btn-primary">Lưu thay đổi</button>
      </form>
    </div>
  );
};

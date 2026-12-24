import React, { useEffect, useState } from "react";
import { Plus } from "lucide-react";
import { useAuth } from "../../context/AuthContext";
import { api, getErrorMessage } from "../../services/api";
import { Alert, PageHeader } from "../../components/UI";

export const CompanyPositionsPage: React.FC = () => {
  const { user } = useAuth();
  const [positions, setPositions] = useState<any[]>([]);
  const [cycles, setCycles] = useState<any[]>([]);
  const [form, setForm] = useState({ title: "", location: "TP. Hồ Chí Minh", quota: "2", cycle_id: "" });
  const [msg, setMsg] = useState<{ type: "success" | "error"; text: string } | null>(null);

  const load = async () => {
    const [cy, pos] = await Promise.all([
      api.get("/internship-cycles"),
      api.get("/internship-positions", { params: { company_id: user?.company_id } }),
    ]);
    setCycles(cy.data);
    setPositions(pos.data);
    setForm((f) => ({ ...f, cycle_id: f.cycle_id || String(cy.data[0]?.id || "") }));
  };

  useEffect(() => {
    if (user?.company_id) load();
  }, [user]);

  const handleAdd = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!user?.company_id) return;
    try {
      await api.post("/internship-positions", {
        company_id: user.company_id,
        cycle_id: Number(form.cycle_id),
        title: form.title,
        location: form.location,
        quota: Number(form.quota),
      });
      setForm({ ...form, title: "" });
      setMsg({ type: "success", text: "Đã tạo vị trí thực tập mới." });
      load();
    } catch (err) {
      setMsg({ type: "error", text: getErrorMessage(err) });
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader title="Quản lý vị trí & Quota" />
      {msg && <Alert type={msg.type} message={msg.text} />}
      <form onSubmit={handleAdd} className="card p-5 grid sm:grid-cols-4 gap-3">
        <input required className="input" placeholder="Tên vị trí" value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} />
        <input className="input" placeholder="Địa điểm" value={form.location} onChange={(e) => setForm({ ...form, location: e.target.value })} />
        <input type="number" min="1" className="input" placeholder="Quota" value={form.quota} onChange={(e) => setForm({ ...form, quota: e.target.value })} />
        <button type="submit" className="btn-primary"><Plus className="w-4 h-4" /> Tạo vị trí</button>
      </form>
      <div className="card overflow-hidden">
        <table className="w-full">
          <thead><tr><th className="th">Vị trí</th><th className="th">Địa điểm</th><th className="th">Quota</th><th className="th">Trạng thái</th></tr></thead>
          <tbody>
            {positions.map((p) => (
              <tr key={p.id}>
                <td className="td font-medium">{p.title}</td>
                <td className="td">{p.location}</td>
                <td className="td font-semibold">{p.quota}</td>
                <td className="td">{p.status}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

import React, { useEffect, useState } from "react";
import { Plus } from "lucide-react";
import { api, getErrorMessage } from "../../services/api";
import type { Company, InternshipCycle, InternshipPosition } from "../../types";
import { Alert, Badge, LoadingState, PageHeader } from "../../components/UI";

export const AdminInternshipsPage: React.FC = () => {
  const [cycles, setCycles] = useState<InternshipCycle[]>([]);
  const [positions, setPositions] = useState<InternshipPosition[]>([]);
  const [companies, setCompanies] = useState<Company[]>([]);
  const [selectedCycle, setSelectedCycle] = useState<number | null>(null);
  const [loading, setLoading] = useState(true);
  const [msg, setMsg] = useState<{ type: "success" | "error"; text: string } | null>(null);

  const [posForm, setPosForm] = useState({ company_id: "", title: "", location: "Hà Nội", quota: "2" });

  const load = async () => {
    setLoading(true);
    try {
      const [cyRes, coRes] = await Promise.all([api.get("/internship-cycles"), api.get("/companies")]);
      setCycles(cyRes.data);
      setCompanies(coRes.data);
      const cid = selectedCycle ?? cyRes.data[0]?.id ?? null;
      setSelectedCycle(cid);
      if (cid) {
        const pRes = await api.get("/internship-positions", { params: { cycle_id: cid } });
        setPositions(pRes.data);
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, [selectedCycle]);

  const toggleCycleStatus = async (cycle: InternshipCycle, status: string) => {
    try {
      await api.put(`/internship-cycles/${cycle.id}`, { status });
      setMsg({ type: "success", text: `Đã cập nhật trạng thái kỳ sang '${status}'.` });
      load();
    } catch (err) {
      setMsg({ type: "error", text: getErrorMessage(err) });
    }
  };

  const addPosition = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedCycle) return;
    try {
      await api.post("/internship-positions", {
        cycle_id: selectedCycle,
        company_id: Number(posForm.company_id),
        title: posForm.title,
        location: posForm.location,
        quota: Number(posForm.quota),
      });
      setPosForm({ company_id: "", title: "", location: "Hà Nội", quota: "2" });
      setMsg({ type: "success", text: "Đã thêm vị trí thực tập." });
      load();
    } catch (err) {
      setMsg({ type: "error", text: getErrorMessage(err) });
    }
  };

  if (loading) return <LoadingState />;

  return (
    <div className="space-y-6">
      <PageHeader title="Kỳ thực tập & Vị trí tuyển dụng" subtitle="Mở/đóng kỳ đăng ký và quản lý chỉ tiêu (quota) từng vị trí." />
      {msg && <Alert type={msg.type} message={msg.text} />}

      <div className="card p-5">
        <h2 className="font-semibold text-slate-900 mb-3">Danh sách kỳ thực tập</h2>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead><tr><th className="th">Tên kỳ</th><th className="th">Thời gian</th><th className="th">Trạng thái</th><th className="th">Điều khiển</th></tr></thead>
            <tbody>
              {cycles.map((c) => (
                <tr key={c.id} className={selectedCycle === c.id ? "bg-brand-50/40" : ""}>
                  <td className="td font-medium cursor-pointer" onClick={() => setSelectedCycle(c.id)}>{c.name}</td>
                  <td className="td text-xs text-slate-500">{c.start_date} → {c.end_date}</td>
                  <td className="td"><Badge variant={c.status === "open" ? "green" : "amber"}>{c.status}</Badge></td>
                  <td className="td flex gap-2">
                    <button onClick={() => toggleCycleStatus(c, c.status === "open" ? "closed" : "open")} className="btn-secondary text-xs py-1">
                      {c.status === "open" ? "Đóng kỳ" : "Mở kỳ"}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div className="card p-5">
        <h2 className="font-semibold text-slate-900 mb-3">Vị trí thực tập trong kỳ</h2>
        <form onSubmit={addPosition} className="grid sm:grid-cols-5 gap-3 mb-4">
          <select required className="input" value={posForm.company_id} onChange={(e) => setPosForm({ ...posForm, company_id: e.target.value })}>
            <option value="">Chọn doanh nghiệp</option>
            {companies.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
          </select>
          <input required className="input" placeholder="Tên vị trí" value={posForm.title} onChange={(e) => setPosForm({ ...posForm, title: e.target.value })} />
          <input className="input" placeholder="Địa điểm" value={posForm.location} onChange={(e) => setPosForm({ ...posForm, location: e.target.value })} />
          <input required type="number" min="1" className="input" placeholder="Quota" value={posForm.quota} onChange={(e) => setPosForm({ ...posForm, quota: e.target.value })} />
          <button type="submit" className="btn-primary"><Plus className="w-4 h-4" /> Thêm vị trí</button>
        </form>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead><tr><th className="th">Vị trí</th><th className="th">Doanh nghiệp</th><th className="th">Địa điểm</th><th className="th">Chỉ tiêu (Quota)</th><th className="th">Trạng thái</th></tr></thead>
            <tbody>
              {positions.map((p) => (
                <tr key={p.id}>
                  <td className="td font-medium">{p.title}</td>
                  <td className="td">{p.company_name}</td>
                  <td className="td text-slate-500">{p.location || "-"}</td>
                  <td className="td font-semibold">{p.quota}</td>
                  <td className="td"><Badge variant="blue">{p.status}</Badge></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

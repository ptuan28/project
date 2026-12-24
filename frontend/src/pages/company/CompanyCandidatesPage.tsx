import React, { useEffect, useState } from "react";
import { ArrowDown, ArrowUp } from "lucide-react";
import { useAuth } from "../../context/AuthContext";
import { api, getErrorMessage } from "../../services/api";
import { Alert, PageHeader } from "../../components/UI";

export const CompanyCandidatesPage: React.FC = () => {
  const { user } = useAuth();
  const [positions, setPositions] = useState<any[]>([]);
  const [posId, setPosId] = useState<number | null>(null);
  const [candidates, setCandidates] = useState<any[]>([]);
  const [msg, setMsg] = useState<{ type: "success" | "error"; text: string } | null>(null);

  useEffect(() => {
    if (user?.company_id) {
      api.get("/internship-positions", { params: { company_id: user.company_id } }).then((r) => {
        setPositions(r.data);
        if (r.data[0]) setPosId(r.data[0].id);
      });
    }
  }, [user]);

  useEffect(() => {
    if (posId) {
      api.get(`/internship-positions/${posId}/applicants`).then((r) => setCandidates(r.data));
    }
  }, [posId]);

  const move = (idx: number, dir: -1 | 1) => {
    const nxt = [...candidates];
    const t = idx + dir;
    if (t < 0 || t >= nxt.length) return;
    [nxt[idx], nxt[t]] = [nxt[t], nxt[idx]];
    setCandidates(nxt);
  };

  const saveRanking = async () => {
    if (!posId) return;
    try {
      await api.put("/company-preferences", {
        position_id: posId,
        preferences: candidates.map((c, idx) => ({
          student_id: c.student_id,
          rank: idx + 1,
          score: Math.max(1, 10 - idx * 0.5),
        })),
      });
      setMsg({ type: "success", text: "Đã lưu thứ tự ưu tiên ứng viên." });
    } catch (err) {
      setMsg({ type: "error", text: getErrorMessage(err) });
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Ứng viên & Xếp thứ tự ưu tiên"
        action={<button onClick={saveRanking} className="btn-primary">Lưu thứ tự ưu tiên</button>}
      />
      {msg && <Alert type={msg.type} message={msg.text} />}
      <div className="card p-4">
        <label className="label">Chọn vị trí thực tập</label>
        <select className="input max-w-md" value={posId ?? ""} onChange={(e) => setPosId(Number(e.target.value))}>
          {positions.map((p) => <option key={p.id} value={p.id}>{p.title} (Quota {p.quota})</option>)}
        </select>
      </div>
      <div className="card overflow-hidden">
        <table className="w-full">
          <thead><tr><th className="th">Hạng DN</th><th className="th">Sinh viên</th><th className="th">Ngành</th><th className="th">GPA</th><th className="th">Điều chỉnh</th></tr></thead>
          <tbody>
            {candidates.map((c, idx) => (
              <tr key={c.student_id}>
                <td className="td font-bold text-brand-700">#{idx + 1}</td>
                <td className="td font-medium">{c.full_name} <span className="text-xs text-slate-400">{c.student_code}</span></td>
                <td className="td">{c.department_name}</td>
                <td className="td font-semibold">{c.gpa.toFixed(2)}</td>
                <td className="td flex gap-1">
                  <button onClick={() => move(idx, -1)} className="p-1.5 rounded hover:bg-slate-100"><ArrowUp className="w-4 h-4" /></button>
                  <button onClick={() => move(idx, 1)} className="p-1.5 rounded hover:bg-slate-100"><ArrowDown className="w-4 h-4" /></button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

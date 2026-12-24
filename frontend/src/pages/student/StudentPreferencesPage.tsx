import React, { useEffect, useState } from "react";
import { ArrowDown, ArrowUp, Plus, Trash2 } from "lucide-react";
import { api, getErrorMessage } from "../../services/api";
import type { InternshipCycle, InternshipPosition } from "../../types";
import { Alert, LoadingState, PageHeader } from "../../components/UI";

export const StudentPreferencesPage: React.FC = () => {
  const [cycle, setCycle] = useState<InternshipCycle | null>(null);
  const [positions, setPositions] = useState<InternshipPosition[]>([]);
  const [selected, setSelected] = useState<number[]>([]);
  const [loading, setLoading] = useState(true);
  const [msg, setMsg] = useState<{ type: "success" | "error"; text: string } | null>(null);

  useEffect(() => {
    api.get("/internship-cycles").then(async (r) => {
      const c = r.data[0] || null;
      setCycle(c);
      if (c) {
        const [pRes, spRes] = await Promise.all([
          api.get("/internship-positions", { params: { cycle_id: c.id } }),
          api.get("/student-preferences", { params: { cycle_id: c.id } }),
        ]);
        setPositions(pRes.data);
        setSelected(spRes.data.sort((a: any, b: any) => a.rank - b.rank).map((x: any) => x.position_id));
      }
    }).finally(() => setLoading(false));
  }, []);

  const addPos = (id: number) => {
    if (!selected.includes(id)) setSelected([...selected, id]);
  };
  const removePos = (id: number) => setSelected(selected.filter((x) => x !== id));
  const move = (idx: number, dir: -1 | 1) => {
    const nxt = [...selected];
    const target = idx + dir;
    if (target < 0 || target >= nxt.length) return;
    [nxt[idx], nxt[target]] = [nxt[target], nxt[idx]];
    setSelected(nxt);
  };

  const handleSave = async () => {
    if (!cycle) return;
    setMsg(null);
    try {
      await api.put("/student-preferences", {
        cycle_id: cycle.id,
        preferences: selected.map((position_id, idx) => ({ position_id, rank: idx + 1 })),
      });
      setMsg({ type: "success", text: `Đã lưu ${selected.length} nguyện vọng thực tập thành công.` });
    } catch (err) {
      setMsg({ type: "error", text: getErrorMessage(err) });
    }
  };

  if (loading) return <LoadingState />;
  const posMap = Object.fromEntries(positions.map((p) => [p.id, p]));
  const available = positions.filter((p) => !selected.includes(p.id));

  return (
    <div className="space-y-6">
      <PageHeader
        title="Đăng ký nguyện vọng thực tập"
        subtitle={cycle ? `Kỳ: ${cycle.name} · Trạng thái: ${cycle.status}` : "Chưa có kỳ tuyển dụng."}
        action={<button onClick={handleSave} className="btn-primary">Lưu danh sách nguyện vọng</button>}
      />
      {msg && <Alert type={msg.type} message={msg.text} />}

      <div className="grid lg:grid-cols-2 gap-6">
        <div className="card p-5">
          <h2 className="font-semibold text-slate-900 mb-3">Thứ tự nguyện vọng của bạn ({selected.length})</h2>
          {selected.length === 0 ? (
            <p className="text-sm text-slate-500">Chưa chọn vị trí nào. Hãy thêm từ cột bên phải.</p>
          ) : (
            <div className="space-y-2">
              {selected.map((pid, idx) => {
                const p = posMap[pid];
                return (
                  <div key={pid} className="flex items-center justify-between gap-2 p-3 rounded-lg border border-slate-200 bg-slate-50">
                    <div className="flex items-center gap-3 min-w-0">
                      <span className="w-7 h-7 rounded-full bg-brand-600 text-white text-xs font-bold flex items-center justify-center shrink-0">
                        {idx + 1}
                      </span>
                      <div className="min-w-0">
                        <p className="font-medium text-sm text-slate-900 truncate">{p?.title}</p>
                        <p className="text-xs text-slate-500 truncate">{p?.company_name} · Quota {p?.quota}</p>
                      </div>
                    </div>
                    <div className="flex items-center gap-1 shrink-0">
                      <button onClick={() => move(idx, -1)} className="p-1.5 rounded hover:bg-slate-200"><ArrowUp className="w-4 h-4" /></button>
                      <button onClick={() => move(idx, 1)} className="p-1.5 rounded hover:bg-slate-200"><ArrowDown className="w-4 h-4" /></button>
                      <button onClick={() => removePos(pid)} className="p-1.5 rounded text-rose-600 hover:bg-rose-50"><Trash2 className="w-4 h-4" /></button>
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </div>

        <div className="card p-5">
          <h2 className="font-semibold text-slate-900 mb-3">Thêm vị trí khác</h2>
          <div className="space-y-2">
            {available.map((p) => (
              <div key={p.id} className="flex items-center justify-between p-3 rounded-lg border border-slate-200">
                <div>
                  <p className="font-medium text-sm text-slate-900">{p.title}</p>
                  <p className="text-xs text-slate-500">{p.company_name} · Quota {p.quota}</p>
                </div>
                <button onClick={() => addPos(p.id)} className="btn-secondary text-xs py-1">
                  <Plus className="w-3.5 h-3.5" /> Thêm
                </button>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};

import React, { useEffect, useState } from "react";
import { CheckCircle2, Play, Send } from "lucide-react";
import { api, getErrorMessage } from "../../services/api";
import type { InternshipCycle, MatchingRun } from "../../types";
import { Alert, Badge, LoadingState, PageHeader, algoLabel } from "../../components/UI";

const ALGO_OPTIONS = [
  { key: "hospital_residents", label: "Hospital/Residents (T5) – Ghép ổn định nhiều-một" },
  { key: "hopcroft_karp", label: "Hopcroft–Karp (T2) – Tối đa số lượng cặp ghép" },
  { key: "hungarian", label: "Hungarian (T3) – Tối đa tổng lợi ích/trọng số" },
  { key: "gale_shapley", label: "Gale–Shapley (T1) – Ghép ổn định 1–1 (quota=1)" },
  { key: "diversity_milp", label: "HiGHS MILP (F6) – Đa dạng ngành học" },
];

export const AdminMatchingPage: React.FC = () => {
  const [cycles, setCycles] = useState<InternshipCycle[]>([]);
  const [cycleId, setCycleId] = useState<number | null>(null);
  const [algorithm, setAlgorithm] = useState("hospital_residents");
  const [runs, setRuns] = useState<MatchingRun[]>([]);
  const [selectedRun, setSelectedRun] = useState<any>(null);
  const [blockingPairs, setBlockingPairs] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [running, setRunning] = useState(false);
  const [msg, setMsg] = useState<{ type: "success" | "error"; text: string } | null>(null);

  const loadRuns = async (cid: number) => {
    const rRes = await api.get("/matching-runs", { params: { run_type: "internship", internship_cycle_id: cid } });
    setRuns(rRes.data);
  };

  useEffect(() => {
    api.get("/internship-cycles").then((r) => {
      setCycles(r.data);
      const first = r.data[0]?.id ?? null;
      setCycleId(first);
      if (first) loadRuns(first).finally(() => setLoading(false));
      else setLoading(false);
    });
  }, []);

  const handleRun = async () => {
    if (!cycleId) return;
    setRunning(true);
    setMsg(null);
    try {
      const res = await api.post("/matching/internship/run", {
        cycle_id: cycleId,
        algorithm,
        use_diversity_constraints: algorithm === "diversity_milp",
      });
      await loadRuns(cycleId);
      setMsg({ type: "success", text: `Đã chạy xong #${res.data.id} (${algoLabel(algorithm)}) trong ${res.data.runtime_ms} ms. Trạng thái: ${res.data.status}.` });
      inspectRun(res.data.id);
    } catch (err) {
      setMsg({ type: "error", text: getErrorMessage(err) });
    } finally {
      setRunning(false);
    }
  };

  const inspectRun = async (runId: number) => {
    const [res, bps] = await Promise.all([
      api.get(`/matching-runs/${runId}/results`),
      api.get("/blocking-pairs", { params: { matching_run_id: runId } }),
    ]);
    setSelectedRun(res.data);
    setBlockingPairs(bps.data);
  };

  const handlePublish = async (runId: number) => {
    try {
      await api.post(`/matching-runs/${runId}/publish`);
      if (cycleId) await loadRuns(cycleId);
      setMsg({ type: "success", text: `Đã công bố kết quả lần chạy #${runId} cho sinh viên và doanh nghiệp.` });
    } catch (err) {
      setMsg({ type: "error", text: getErrorMessage(err) });
    }
  };

  if (loading) return <LoadingState />;

  return (
    <div className="space-y-6">
      <PageHeader
        title="Chạy & So sánh thuật toán ghép thực tập"
        subtitle="Phân biệt rõ 3 mục tiêu: Tối đa số lượng (Hopcroft–Karp), Tối đa trọng số (Hungarian), và Ổn định (Gale–Shapley / HR)."
      />
      {msg && <Alert type={msg.type} message={msg.text} />}

      <div className="card p-5">
        <div className="grid md:grid-cols-4 gap-4 items-end">
          <div>
            <label className="label">Kỳ thực tập</label>
            <select className="input" value={cycleId ?? ""} onChange={(e) => { const id = Number(e.target.value); setCycleId(id); loadRuns(id); }}>
              {cycles.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
            </select>
          </div>
          <div className="md:col-span-2">
            <label className="label">Thuật toán</label>
            <select className="input" value={algorithm} onChange={(e) => setAlgorithm(e.target.value)}>
              {ALGO_OPTIONS.map((o) => <option key={o.key} value={o.key}>{o.label}</option>)}
            </select>
          </div>
          <button onClick={handleRun} disabled={running} className="btn-primary py-2.5">
            <Play className="w-4 h-4" /> {running ? "Đang chạy..." : "Khởi chạy thuật toán"}
          </button>
        </div>
      </div>

      <div className="card overflow-hidden">
        <div className="p-4 border-b border-slate-200 font-semibold text-slate-900">Lịch sử & Bảng so sánh các lần chạy</div>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr>
                <th className="th">#ID</th>
                <th className="th">Thuật toán</th>
                <th className="th">Ghép / Chưa ghép</th>
                <th className="th">Tổng Utility</th>
                <th className="th">Blocking Pairs</th>
                <th className="th">Hạng TB (SV)</th>
                <th className="th">NV1 (%)</th>
                <th className="th">Thời gian</th>
                <th className="th">Trạng thái</th>
                <th className="th">Thao tác</th>
              </tr>
            </thead>
            <tbody>
              {runs.map((r) => {
                const m = r.metrics || {};
                return (
                  <tr key={r.id} className="hover:bg-slate-50">
                    <td className="td font-mono text-xs">#{r.id}</td>
                    <td className="td font-medium">{algoLabel(r.algorithm)}</td>
                    <td className="td">{m.matched_count ?? 0} / {m.unmatched_count ?? 0}</td>
                    <td className="td font-semibold">{m.total_utility ?? 0}</td>
                    <td className="td">
                      <Badge variant={(m.blocking_pairs_count ?? 0) === 0 ? "green" : "red"}>
                        {m.blocking_pairs_count ?? 0}
                      </Badge>
                    </td>
                    <td className="td">{m.avg_student_rank ?? "-"}</td>
                    <td className="td">{m.first_choice_rate_pct ?? 0}%</td>
                    <td className="td text-xs">{r.runtime_ms} ms</td>
                    <td className="td">
                      {r.is_published ? <Badge variant="green"><CheckCircle2 className="w-3 h-3 mr-1" />Published</Badge> : <Badge variant={r.status === "infeasible" ? "red" : "slate"}>{r.status}</Badge>}
                    </td>
                    <td className="td flex gap-2">
                      <button onClick={() => inspectRun(r.id)} className="btn-secondary text-xs py-1">Chi tiết</button>
                      {!r.is_published && r.status === "completed" && (
                        <button onClick={() => handlePublish(r.id)} className="btn-primary text-xs py-1">
                          <Send className="w-3 h-3" /> Công bố
                        </button>
                      )}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>

      {selectedRun && (
        <div className="grid lg:grid-cols-2 gap-6">
          <div className="card overflow-hidden">
            <div className="p-4 border-b border-slate-200 font-semibold text-slate-900">
              Kết quả ghép – Lần chạy #{selectedRun.run.id} ({algoLabel(selectedRun.run.algorithm)})
            </div>
            <div className="max-h-96 overflow-y-auto">
              <table className="w-full">
                <thead><tr><th className="th">Sinh viên</th><th className="th">Vị trí</th><th className="th">Hạng SV</th><th className="th">Hạng DN</th></tr></thead>
                <tbody>
                  {selectedRun.matches.map((m: any) => (
                    <tr key={m.id}>
                      <td className="td font-medium">{m.student_name} <span className="text-xs text-slate-400">({m.department_code})</span></td>
                      <td className="td">{m.position_title}<span className="block text-xs text-slate-400">{m.company_name}</span></td>
                      <td className="td"><Badge variant={m.student_rank === 1 ? "green" : "blue"}>NV {m.student_rank}</Badge></td>
                      <td className="td">#{m.position_rank ?? "-"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          <div className="card overflow-hidden">
            <div className="p-4 border-b border-slate-200 font-semibold text-slate-900 flex items-center justify-between">
              <span>Cặp chặn (Blocking Pairs)</span>
              <Badge variant={blockingPairs.length === 0 ? "green" : "red"}>{blockingPairs.length} cặp</Badge>
            </div>
            {blockingPairs.length === 0 ? (
              <div className="p-6 text-sm text-emerald-700 bg-emerald-50/50">
                Nghiệm ổn định tuyệt đối: không tồn tại cặp chặn (blocking pair) nào.
              </div>
            ) : (
              <div className="max-h-96 overflow-y-auto divide-y divide-slate-100">
                {blockingPairs.map((bp) => (
                  <div key={bp.id} className="p-4 text-sm">
                    <p className="font-semibold text-slate-900">{bp.student_name} ↔ {bp.position_title}</p>
                    <p className="text-xs text-slate-600 mt-1">{bp.reason}</p>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

import React, { useEffect, useState } from "react";
import { api } from "../../services/api";
import type { MatchingRun } from "../../types";
import { Badge, EmptyState, LoadingState, PageHeader, algoLabel } from "../../components/UI";

export const StudentResultsPage: React.FC = () => {
  const [runs, setRuns] = useState<MatchingRun[]>([]);
  const [explain, setExplain] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get("/matching-runs", { params: { run_type: "internship" } })
      .then(async (r) => {
        setRuns(r.data);
        if (r.data.length > 0) {
          const ex = await api.get(`/matching-runs/${r.data[0].id}/explain`);
          setExplain(ex.data);
        }
      })
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <LoadingState />;

  return (
    <div className="space-y-6">
      <PageHeader title="Kết quả ghép thực tập & Giải thích (F3)" subtitle="Theo dõi vị trí nhận được và lý do minh bạch cho các nguyện vọng cao hơn." />

      {!explain ? (
        <div className="card"><EmptyState title="Chưa có kết quả ghép thực tập nào được công bố." /></div>
      ) : (
        <>
          <div className="card p-6">
            <div className="flex flex-wrap items-center justify-between gap-2 mb-4">
              <h2 className="font-bold text-slate-900">Đợt chạy: #{explain.matching_run_id} · {algoLabel(explain.algorithm)}</h2>
              <select
                className="input max-w-xs"
                value={explain.matching_run_id}
                onChange={(e) => api.get(`/matching-runs/${e.target.value}/explain`).then((r) => setExplain(r.data))}
              >
                {runs.map((r) => <option key={r.id} value={r.id}>#{r.id} – {algoLabel(r.algorithm)}</option>)}
              </select>
            </div>
            {explain.assigned_position_name ? (
              <div className="p-4 rounded-lg bg-emerald-50 border border-emerald-200 text-emerald-900">
                <p className="text-xs font-semibold uppercase">Vị trí được phân bổ</p>
                <p className="text-lg font-bold mt-1">{explain.assigned_position_name}</p>
              </div>
            ) : (
              <div className="p-4 rounded-lg bg-amber-50 border border-amber-200 text-amber-900">
                Bạn chưa được ghép vào vị trí nào trong lần chạy này.
              </div>
            )}
          </div>

          <div className="card p-6">
            <h3 className="font-bold text-slate-900 mb-3">Giải thích cho các nguyện vọng xếp trên</h3>
            {explain.explanations.length === 0 ? (
              <p className="text-sm text-emerald-700">Bạn đã nhận được nguyện vọng cao nhất (NV1)!</p>
            ) : (
              <div className="space-y-3">
                {explain.explanations.map((ex: any) => (
                  <div key={ex.position_id} className="p-4 rounded-lg border border-slate-200 bg-slate-50">
                    <div className="flex items-center justify-between">
                      <p className="font-semibold text-slate-900">NV {ex.student_rank}: {ex.position_name}</p>
                      <Badge variant="amber">{ex.reason_code}</Badge>
                    </div>
                    <p className="text-sm text-slate-600 mt-1">{ex.message}</p>
                  </div>
                ))}
              </div>
            )}
          </div>
        </>
      )}
    </div>
  );
};

import React, { useEffect, useState } from "react";
import { Play } from "lucide-react";
import { api } from "../../services/api";
import type { AlgorithmInfo } from "../../types";
import { Badge, LoadingState, PageHeader } from "../../components/UI";

export const AdminAlgorithmsPage: React.FC = () => {
  const [catalog, setCatalog] = useState<AlgorithmInfo[]>([]);
  const [t4, setT4] = useState<any>(null);
  const [t6, setT6] = useState<any>(null);
  const [t7, setT7] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get("/algorithms").then((r) => setCatalog(r.data)).finally(() => setLoading(false));
  }, []);

  if (loading) return <LoadingState />;

  return (
    <div className="space-y-6">
      <PageHeader
        title="Phòng lab thuật toán T1–T7 & HiGHS"
        subtitle="Cơ sở toán học, độ phức tạp, giả thiết áp dụng và các kiểm chứng trực quan cho bài tập lớn Toán rời rạc."
      />

      <div className="grid md:grid-cols-2 gap-4">
        {catalog.map((a) => (
          <div key={a.code} className="card p-5">
            <div className="flex items-start justify-between gap-2">
              <div>
                <Badge variant="indigo">{a.code}</Badge>
                <h3 className="font-bold text-slate-900 mt-2">{a.name}</h3>
              </div>
              <span className="text-xs font-mono bg-slate-100 px-2 py-1 rounded text-slate-700">{a.time_complexity}</span>
            </div>
            <p className="text-sm text-slate-600 mt-2">{a.objective}</p>
            <div className="mt-3 text-xs space-y-1">
              <p className="font-semibold text-emerald-700">Đảm bảo:</p>
              <ul className="list-disc list-inside text-slate-600">
                {a.guarantees.map((g) => <li key={g}>{g}</li>)}
              </ul>
              <p className="font-semibold text-amber-700 pt-1">Giới hạn:</p>
              <ul className="list-disc list-inside text-slate-600">
                {a.limitations.map((l) => <li key={l}>{l}</li>)}
              </ul>
            </div>
          </div>
        ))}
      </div>

      {/* Interactive Labs */}
      <div className="grid lg:grid-cols-3 gap-6">
        <div className="card p-5 space-y-3">
          <h3 className="font-bold text-slate-900">Kiểm chứng T4: Manipulation</h3>
          <p className="text-xs text-slate-500">Minh họa phía đề nghị trung thực (strategy-proof) còn phía nhận có thể thao túng.</p>
          <button onClick={() => api.get("/algorithms/lab/t4-manipulation").then((r) => setT4(r.data))} className="btn-primary text-xs">
            <Play className="w-3.5 h-3.5" /> Chạy thí nghiệm T4
          </button>
          {t4 && (
            <div className="text-xs bg-slate-50 p-3 rounded-lg border border-slate-200 space-y-2">
              <p><strong>Thao túng phía nhận (P1):</strong> {t4.receiver_manipulation_example.p1_improved ? "✅ Thành công (từ hạng " + t4.receiver_manipulation_example.honest_p1_rank_got + " lên hạng " + t4.receiver_manipulation_example.manipulated_p1_rank_got + ")" : "Không"}</p>
              <p><strong>Khai gian phía đề nghị (S1):</strong> {t4.proposer_lie_check.s1_improved ? "Có lợi" : "✅ Bị thiệt (không có lợi)"}</p>
            </div>
          )}
        </div>

        <div className="card p-5 space-y-3">
          <h3 className="font-bold text-slate-900">Kiểm chứng T6: Rotations & Egalitarian</h3>
          <p className="text-xs text-slate-500">Liệt kê toàn bộ ghép cặp ổn định trên mẫu 4×4 và chọn nghiệm công bằng nhất.</p>
          <button onClick={() => api.post("/algorithms/lab/t6-rotations").then((r) => setT6(r.data))} className="btn-primary text-xs">
            <Play className="w-3.5 h-3.5" /> Chạy thí nghiệm T6
          </button>
          {t6 && (
            <div className="text-xs bg-slate-50 p-3 rounded-lg border border-slate-200 space-y-1">
              <p><strong>Tổng số nghiệm ổn định:</strong> {t6.count}</p>
              <p><strong>Chi phí công bằng nhỏ nhất:</strong> {t6.egalitarian?.egalitarian_cost}</p>
              <p className="font-mono text-[11px]">{JSON.stringify(t6.egalitarian?.matching)}</p>
            </div>
          )}
        </div>

        <div className="card p-5 space-y-3">
          <h3 className="font-bold text-slate-900">Kiểm chứng T7: Irving vs Brute-force</h3>
          <p className="text-xs text-slate-500">Kiểm tra trường hợp có nghiệm ổn định và trường hợp vô nghiệm kinh điển (n=4).</p>
          <button onClick={() => api.post("/algorithms/lab/t7-roommates-demo").then((r) => setT7(r.data))} className="btn-primary text-xs">
            <Play className="w-3.5 h-3.5" /> Chạy thí nghiệm T7
          </button>
          {t7 && (
            <div className="text-xs bg-slate-50 p-3 rounded-lg border border-slate-200 space-y-2">
              <p><strong>Ca có nghiệm:</strong> Khớp oracle: {t7.solvable_case.matches_oracle ? "✅ Đúng" : "❌ Sai"}</p>
              <p><strong>Ca vô nghiệm:</strong> Phát hiện đúng: {t7.unsolvable_case.matches_oracle ? "✅ Đúng" : "❌ Sai"} · Fallback BP: {t7.unsolvable_case.fallback_blocking_pairs.length}</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

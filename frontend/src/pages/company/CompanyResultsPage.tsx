import React, { useEffect, useState } from "react";
import { api } from "../../services/api";
import { Badge, EmptyState, LoadingState, PageHeader, algoLabel } from "../../components/UI";

export const CompanyResultsPage: React.FC = () => {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get("/matching-runs", { params: { run_type: "internship" } })
      .then(async (r) => {
        if (r.data[0]) {
          const det = await api.get(`/matching-runs/${r.data[0].id}/results`);
          setData(det.data);
        }
      })
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <LoadingState />;

  return (
    <div>
      <PageHeader title="Kết quả ghép thực tập" subtitle={data ? `Đợt chạy #${data.run.id} · ${algoLabel(data.run.algorithm)}` : ""} />
      <div className="card overflow-hidden">
        {!data || data.matches.length === 0 ? (
          <EmptyState title="Chưa có sinh viên nào được ghép cho doanh nghiệp." />
        ) : (
          <table className="w-full">
            <thead><tr><th className="th">Sinh viên</th><th className="th">Vị trí</th><th className="th">Hạng SV</th><th className="th">Hạng DN</th></tr></thead>
            <tbody>
              {data.matches.map((m: any) => (
                <tr key={m.id}>
                  <td className="td font-medium">{m.student_name} <span className="text-xs text-slate-400">({m.student_code})</span></td>
                  <td className="td">{m.position_title}</td>
                  <td className="td"><Badge variant="blue">NV {m.student_rank}</Badge></td>
                  <td className="td">#{m.position_rank}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
};

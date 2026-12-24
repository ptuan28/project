import React, { useEffect, useState } from "react";
import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { api } from "../../services/api";
import { LoadingState, PageHeader, algoLabel } from "../../components/UI";

export const AdminReportsPage: React.FC = () => {
  const [data, setData] = useState<any>(null);

  useEffect(() => {
    api.get("/statistics/overview").then((r) => setData(r.data));
  }, []);

  if (!data) return <LoadingState />;
  const rows = data.algorithm_comparison || [];

  return (
    <div className="space-y-6">
      <PageHeader title="Thống kê & Báo cáo đánh giá" subtitle="Tổng hợp các chỉ số định lượng giữa các phương pháp ghép cặp." />

      <div className="card p-5">
        <h2 className="font-semibold text-slate-900 mb-4">Tổng Utility & Tỷ lệ Nguyện vọng 1 (%)</h2>
        <div className="h-72">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={rows.map((r: any) => ({ ...r, name: algoLabel(r.algorithm).split(" (")[0] }))}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
              <XAxis dataKey="name" tick={{ fontSize: 12 }} />
              <YAxis tick={{ fontSize: 12 }} />
              <Tooltip />
              <Legend />
              <Bar dataKey="total_utility" name="Tổng Utility" fill="#4f46e5" radius={[4, 4, 0, 0]} />
              <Bar dataKey="first_choice_rate_pct" name="Tỷ lệ NV1 (%)" fill="#10b981" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="card overflow-hidden">
        <table className="w-full">
          <thead>
            <tr>
              <th className="th">Thuật toán</th>
              <th className="th">Đã ghép</th>
              <th className="th">Utility</th>
              <th className="th">Blocking Pairs</th>
              <th className="th">Hạng TB</th>
              <th className="th">NV1 (%)</th>
              <th className="th">Runtime (ms)</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((r: any) => (
              <tr key={r.run_id}>
                <td className="td font-medium">{algoLabel(r.algorithm)}</td>
                <td className="td">{r.matched_count}</td>
                <td className="td">{r.total_utility}</td>
                <td className="td">{r.blocking_pairs_count}</td>
                <td className="td">{r.avg_student_rank}</td>
                <td className="td">{r.first_choice_rate_pct}%</td>
                <td className="td font-mono text-xs">{r.runtime_ms}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

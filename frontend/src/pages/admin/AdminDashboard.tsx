import React, { useEffect, useState } from "react";
import { Briefcase, Building2, GitCompare, Home, Users } from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { api } from "../../services/api";
import { LoadingState, PageHeader, StatCard, algoLabel } from "../../components/UI";

export const AdminDashboard: React.FC = () => {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get("/statistics/overview")
      .then((r) => setData(r.data))
      .finally(() => setLoading(false));
  }, []);

  if (loading || !data) return <LoadingState />;
  const c = data.counts;
  const chartData = (data.algorithm_comparison || []).map((row: any) => ({
    name: algoLabel(row.algorithm).split(" (")[0],
    matched: row.matched_count,
    utility: row.total_utility,
    blocking_pairs: row.blocking_pairs_count,
  }));

  return (
    <div>
      <PageHeader
        title="Tổng quan quản trị"
        subtitle="Theo dõi dữ liệu thực tập, ký túc xá và so sánh hiệu quả các thuật toán ghép cặp."
      />

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4 mb-6">
        <StatCard label="Sinh viên" value={c.students} hint={`${c.departments} ngành học`} icon={<Users className="w-5 h-5" />} accent="blue" />
        <StatCard label="Doanh nghiệp" value={c.companies} hint={`${c.positions} vị trí (${c.total_quota} chỉ tiêu)`} icon={<Building2 className="w-5 h-5" />} accent="indigo" />
        <StatCard label="Phòng KTX" value={c.rooms} hint={`Sức chứa ${c.total_room_capacity} chỗ · ${c.dorm_applications} đơn`} icon={<Home className="w-5 h-5" />} accent="emerald" />
        <StatCard label="Lần chạy thuật toán" value={c.matching_runs} hint={`${c.internship_cycles} kỳ TT · ${c.dorm_cycles} kỳ KTX`} icon={<GitCompare className="w-5 h-5" />} accent="amber" />
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        <div className="card p-5">
          <h2 className="font-semibold text-slate-900 mb-4 flex items-center gap-2">
            <Briefcase className="w-4 h-4 text-brand-600" />
            So sánh tổng lợi ích & số cặp ghép theo thuật toán
          </h2>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="name" tick={{ fontSize: 12 }} />
                <YAxis tick={{ fontSize: 12 }} />
                <Tooltip />
                <Legend />
                <Bar dataKey="matched" name="SV được ghép" fill="#2563eb" radius={[4, 4, 0, 0]} />
                <Bar dataKey="blocking_pairs" name="Blocking pairs" fill="#ef4444" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card p-5">
          <h2 className="font-semibold text-slate-900 mb-4">Phân bố sinh viên theo ngành học</h2>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.department_distribution}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="code" tick={{ fontSize: 12 }} />
                <YAxis allowDecimals={false} tick={{ fontSize: 12 }} />
                <Tooltip />
                <Bar dataKey="student_count" name="Số sinh viên" fill="#0d9488" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
};

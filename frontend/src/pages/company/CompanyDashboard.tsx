import React, { useEffect, useState } from "react";
import { Briefcase, Users } from "lucide-react";
import { useAuth } from "../../context/AuthContext";
import { api } from "../../services/api";
import { PageHeader, StatCard } from "../../components/UI";

export const CompanyDashboard: React.FC = () => {
  const { user } = useAuth();
  const [positions, setPositions] = useState<any[]>([]);

  useEffect(() => {
    if (user?.company_id) {
      api.get("/internship-positions", { params: { company_id: user.company_id } }).then((r) => setPositions(r.data));
    }
  }, [user]);

  const totalQuota = positions.reduce((acc, p) => acc + (p.quota || 0), 0);

  return (
    <div>
      <PageHeader title="Tổng quan doanh nghiệp" subtitle="Quản lý vị trí tuyển dụng, xếp hạng ứng viên và theo dõi kết quả ghép." />
      <div className="grid sm:grid-cols-2 gap-4 mb-6">
        <StatCard label="Vị trí đang quản lý" value={positions.length} icon={<Briefcase className="w-5 h-5" />} accent="blue" />
        <StatCard label="Tổng chỉ tiêu (Quota)" value={totalQuota} icon={<Users className="w-5 h-5" />} accent="emerald" />
      </div>
      <div className="card p-5">
        <h2 className="font-semibold text-slate-900 mb-3">Danh sách vị trí của doanh nghiệp</h2>
        <table className="w-full">
          <thead><tr><th className="th">Vị trí</th><th className="th">Địa điểm</th><th className="th">Chỉ tiêu</th><th className="th">Trạng thái</th></tr></thead>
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

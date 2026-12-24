import React, { useEffect, useState } from "react";
import { api } from "../../services/api";
import type { InternshipPosition } from "../../types";
import { Badge, LoadingState, PageHeader } from "../../components/UI";

export const StudentPositionsPage: React.FC = () => {
  const [positions, setPositions] = useState<InternshipPosition[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get("/internship-positions").then((r) => setPositions(r.data)).finally(() => setLoading(false));
  }, []);

  if (loading) return <LoadingState />;

  return (
    <div>
      <PageHeader title="Danh sách vị trí thực tập" subtitle="Các vị trí mở tuyển dụng từ doanh nghiệp đối tác." />
      <div className="grid md:grid-cols-2 gap-4">
        {positions.map((p) => (
          <div key={p.id} className="card p-5">
            <div className="flex items-start justify-between gap-2">
              <div>
                <h3 className="font-bold text-slate-900">{p.title}</h3>
                <p className="text-sm text-brand-600 font-medium">{p.company_name}</p>
              </div>
              <Badge variant="blue">Chỉ tiêu: {p.quota}</Badge>
            </div>
            <p className="text-sm text-slate-600 mt-3">{p.description || "Đang cập nhật mô tả công việc."}</p>
            <div className="mt-3 flex items-center justify-between text-xs text-slate-500">
              <span>Địa điểm: {p.location || "Linh hoạt"}</span>
              <Badge variant={p.status === "open" ? "green" : "slate"}>{p.status}</Badge>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Briefcase, ClipboardList, Home, ShieldCheck } from "lucide-react";
import { useAuth } from "../../context/AuthContext";
import { api } from "../../services/api";
import { PageHeader, StatCard } from "../../components/UI";

export const StudentDashboard: React.FC = () => {
  const { user } = useAuth();
  const [posCount, setPosCount] = useState(0);
  const [prefCount, setPrefCount] = useState(0);
  const [runsCount, setRunsCount] = useState(0);

  useEffect(() => {
    api.get("/internship-cycles").then(async (r) => {
      const cid = r.data[0]?.id;
      if (cid) {
        const [p, sp, mr] = await Promise.all([
          api.get("/internship-positions", { params: { cycle_id: cid } }),
          api.get("/student-preferences", { params: { cycle_id: cid } }),
          api.get("/matching-runs", { params: { run_type: "internship", internship_cycle_id: cid } }),
        ]);
        setPosCount(p.data.length);
        setPrefCount(sp.data.length);
        setRunsCount(mr.data.length);
      }
    });
  }, []);

  return (
    <div>
      <PageHeader
        title={`Xin chào, ${user?.student?.full_name || user?.email}`}
        subtitle={`MSSV: ${user?.student?.student_code || "-"} · GPA: ${user?.student?.gpa?.toFixed(2) || "-"}`}
      />
      <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
        <StatCard label="Vị trí đang mở" value={posCount} icon={<Briefcase className="w-5 h-5" />} accent="blue" />
        <StatCard label="Nguyện vọng đã nộp" value={prefCount} icon={<ClipboardList className="w-5 h-5" />} accent="emerald" />
        <StatCard label="Đợt kết quả" value={runsCount} icon={<ShieldCheck className="w-5 h-5" />} accent="indigo" />
        <StatCard label="Ký túc xá" value="2 / 4 / 6" hint="Phòng tương hỗ" icon={<Home className="w-5 h-5" />} accent="amber" />
      </div>
      <div className="grid md:grid-cols-2 gap-4">
        <Link to="/student/preferences" className="card p-6 hover:border-brand-400 transition-colors">
          <h3 className="font-bold text-slate-900">Đăng ký nguyện vọng thực tập</h3>
          <p className="text-sm text-slate-600 mt-1">Chọn và sắp xếp thứ tự ưu tiên các vị trí thực tập trong kỳ hiện tại.</p>
        </Link>
        <Link to="/student/results" className="card p-6 hover:border-brand-400 transition-colors">
          <h3 className="font-bold text-slate-900">Xem kết quả & Giải thích (F3)</h3>
          <p className="text-sm text-slate-600 mt-1">Kiểm tra vị trí được ghép và lý do minh bạch nếu chưa đạt nguyện vọng cao hơn.</p>
        </Link>
        <Link to="/student/dorm" className="card p-6 hover:border-brand-400 transition-colors md:col-span-2">
          <h3 className="font-bold text-slate-900">Đăng ký ký túc xá & Chọn bạn cùng phòng</h3>
          <p className="text-sm text-slate-600 mt-1">Gửi đơn KTX, chọn bạn cùng phòng tương hỗ và theo dõi kết quả phân phòng.</p>
        </Link>
      </div>
    </div>
  );
};

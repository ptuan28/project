import React, { useEffect, useState } from "react";
import { Plus } from "lucide-react";
import { api, getErrorMessage } from "../../services/api";
import type { Company, Department, InternshipCycle } from "../../types";
import { Alert, Badge, LoadingState, PageHeader } from "../../components/UI";

export const AdminCompaniesPage: React.FC = () => {
  const [companies, setCompanies] = useState<Company[]>([]);
  const [departments, setDepartments] = useState<Department[]>([]);
  const [cycles, setCycles] = useState<InternshipCycle[]>([]);
  const [quotas, setQuotas] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [msg, setMsg] = useState<{ type: "success" | "error"; text: string } | null>(null);

  const [compForm, setCompForm] = useState({ name: "", address: "", description: "" });
  const [deptForm, setDeptForm] = useState({ code: "", name: "" });
  const [quotaForm, setQuotaForm] = useState({ company_id: "", cycle_id: "", department_id: "", min_count: "1", min_ratio: "0.2" });

  const load = async () => {
    setLoading(true);
    try {
      const [cRes, dRes, cyRes, qRes] = await Promise.all([
        api.get("/companies"),
        api.get("/departments"),
        api.get("/internship-cycles"),
        api.get("/diversity-quotas"),
      ]);
      setCompanies(cRes.data);
      setDepartments(dRes.data);
      setCycles(cyRes.data);
      setQuotas(qRes.data);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const addCompany = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post("/companies", compForm);
      setCompForm({ name: "", address: "", description: "" });
      setMsg({ type: "success", text: "Đã thêm doanh nghiệp." });
      load();
    } catch (err) {
      setMsg({ type: "error", text: getErrorMessage(err) });
    }
  };

  const addDept = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post("/departments", deptForm);
      setDeptForm({ code: "", name: "" });
      setMsg({ type: "success", text: "Đã thêm ngành học." });
      load();
    } catch (err) {
      setMsg({ type: "error", text: getErrorMessage(err) });
    }
  };

  const addQuota = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post("/diversity-quotas", {
        company_id: Number(quotaForm.company_id),
        cycle_id: Number(quotaForm.cycle_id),
        department_id: Number(quotaForm.department_id),
        min_count: Number(quotaForm.min_count),
        min_ratio: Number(quotaForm.min_ratio),
      });
      setMsg({ type: "success", text: "Đã lưu ràng buộc đa dạng ngành (F6)." });
      load();
    } catch (err) {
      setMsg({ type: "error", text: getErrorMessage(err) });
    }
  };

  if (loading) return <LoadingState />;

  return (
    <div className="space-y-6">
      <PageHeader
        title="Doanh nghiệp, Ngành học & Ràng buộc đa dạng (F6)"
        subtitle="Quản lý đối tác tuyển dụng, danh mục ngành và thiết lập chỉ tiêu đa dạng ngành dùng cho HiGHS MILP."
      />
      {msg && <Alert type={msg.type} message={msg.text} />}

      <div className="grid lg:grid-cols-2 gap-6">
        <div className="card p-5">
          <h2 className="font-semibold text-slate-900 mb-3">Danh sách doanh nghiệp</h2>
          <form onSubmit={addCompany} className="flex flex-col sm:flex-row gap-2 mb-4">
            <input required className="input" placeholder="Tên doanh nghiệp" value={compForm.name} onChange={(e) => setCompForm({ ...compForm, name: e.target.value })} />
            <input className="input" placeholder="Địa chỉ" value={compForm.address} onChange={(e) => setCompForm({ ...compForm, address: e.target.value })} />
            <button type="submit" className="btn-primary shrink-0"><Plus className="w-4 h-4" /> Thêm</button>
          </form>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead><tr><th className="th">Tên</th><th className="th">Địa chỉ</th><th className="th">Trạng thái</th></tr></thead>
              <tbody>
                {companies.map((c) => (
                  <tr key={c.id}>
                    <td className="td font-medium">{c.name}</td>
                    <td className="td text-slate-500">{c.address || "-"}</td>
                    <td className="td"><Badge variant="green">{c.status}</Badge></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div className="card p-5">
          <h2 className="font-semibold text-slate-900 mb-3">Danh mục ngành học</h2>
          <form onSubmit={addDept} className="flex flex-col sm:flex-row gap-2 mb-4">
            <input required className="input max-w-[120px]" placeholder="Mã (AI)" value={deptForm.code} onChange={(e) => setDeptForm({ ...deptForm, code: e.target.value })} />
            <input required className="input" placeholder="Tên ngành học" value={deptForm.name} onChange={(e) => setDeptForm({ ...deptForm, name: e.target.value })} />
            <button type="submit" className="btn-primary shrink-0"><Plus className="w-4 h-4" /> Thêm</button>
          </form>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead><tr><th className="th">Mã ngành</th><th className="th">Tên ngành</th></tr></thead>
              <tbody>
                {departments.map((d) => (
                  <tr key={d.id}>
                    <td className="td font-mono"><Badge variant="indigo">{d.code}</Badge></td>
                    <td className="td font-medium">{d.name}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>

      <div className="card p-5">
        <h2 className="font-semibold text-slate-900 mb-3">Ràng buộc đa dạng ngành học theo doanh nghiệp (HiGHS MILP)</h2>
        <form onSubmit={addQuota} className="grid sm:grid-cols-6 gap-3 mb-4">
          <select required className="input" value={quotaForm.cycle_id} onChange={(e) => setQuotaForm({ ...quotaForm, cycle_id: e.target.value })}>
            <option value="">Chọn kỳ TT</option>
            {cycles.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
          </select>
          <select required className="input" value={quotaForm.company_id} onChange={(e) => setQuotaForm({ ...quotaForm, company_id: e.target.value })}>
            <option value="">Chọn DN</option>
            {companies.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
          </select>
          <select required className="input" value={quotaForm.department_id} onChange={(e) => setQuotaForm({ ...quotaForm, department_id: e.target.value })}>
            <option value="">Chọn ngành</option>
            {departments.map((d) => <option key={d.id} value={d.id}>{d.code}</option>)}
          </select>
          <input type="number" min="0" className="input" placeholder="Min count" value={quotaForm.min_count} onChange={(e) => setQuotaForm({ ...quotaForm, min_count: e.target.value })} />
          <input type="number" step="0.05" min="0" max="1" className="input" placeholder="Min ratio (0–1)" value={quotaForm.min_ratio} onChange={(e) => setQuotaForm({ ...quotaForm, min_ratio: e.target.value })} />
          <button type="submit" className="btn-primary">Lưu ràng buộc</button>
        </form>
        <table className="w-full">
          <thead><tr><th className="th">Doanh nghiệp</th><th className="th">Ngành</th><th className="th">Tối thiểu (SV)</th><th className="th">Tỷ lệ tối thiểu</th></tr></thead>
          <tbody>
            {quotas.map((q) => (
              <tr key={q.id}>
                <td className="td font-medium">{q.company_name}</td>
                <td className="td">{q.department_name}</td>
                <td className="td">{q.min_count}</td>
                <td className="td">{Math.round(q.min_ratio * 100)}%</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

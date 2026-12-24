import React, { useEffect, useState } from "react";
import { Play, Plus, Send } from "lucide-react";
import { api, getErrorMessage } from "../../services/api";
import type { DormBuilding, DormCycle, MatchingRun, Room } from "../../types";
import { Alert, Badge, LoadingState, PageHeader, algoLabel } from "../../components/UI";

const genderText = (g?: string | null) =>
  g === "male" ? "Nam" : g === "female" ? "Nữ" : g === "mixed" ? "Hỗn hợp" : "Khác";

export const AdminDormPage: React.FC = () => {
  const [cycles, setCycles] = useState<DormCycle[]>([]);
  const [buildings, setBuildings] = useState<DormBuilding[]>([]);
  const [rooms, setRooms] = useState<Room[]>([]);
  const [runs, setRuns] = useState<MatchingRun[]>([]);
  const [selectedRun, setSelectedRun] = useState<any>(null);
  const [cycleId, setCycleId] = useState<number | null>(null);
  const [algo, setAlgo] = useState<"dorm_grouping" | "irving_roommates">("dorm_grouping");
  const [policy, setPolicy] = useState("clique_mutual");
  const [loading, setLoading] = useState(true);
  const [msg, setMsg] = useState<{ type: "success" | "error"; text: string } | null>(null);

  const [buildingForm, setBuildingForm] = useState({ name: "", address: "", gender_policy: "male" });
  const [roomForm, setRoomForm] = useState({ building_id: "", room_number: "", floor: "1", capacity: "4", gender_policy: "male" });

  const load = async () => {
    setLoading(true);
    try {
      const [cRes, bRes, rRes, runRes] = await Promise.all([
        api.get("/dorm-cycles"),
        api.get("/dorm-buildings"),
        api.get("/rooms"),
        api.get("/matching-runs", { params: { run_type: "dorm" } }),
      ]);
      setCycles(cRes.data);
      setBuildings(bRes.data);
      setRooms(rRes.data);
      setRuns(runRes.data);
      setCycleId((prev) => prev ?? cRes.data[0]?.id ?? null);
      if (bRes.data.length > 0 && !roomForm.building_id) {
        setRoomForm((f) => ({
          ...f,
          building_id: String(bRes.data[0].id),
          gender_policy: bRes.data[0].gender_policy,
        }));
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const handleAddBuilding = async (e: React.FormEvent) => {
    e.preventDefault();
    setMsg(null);
    try {
      await api.post("/dorm-buildings", buildingForm);
      setBuildingForm({ name: "", address: "", gender_policy: "male" });
      setMsg({ type: "success", text: "Đã thêm tòa nhà ký túc xá mới." });
      load();
    } catch (err) {
      setMsg({ type: "error", text: getErrorMessage(err) });
    }
  };

  const handleAddRoom = async (e: React.FormEvent) => {
    e.preventDefault();
    setMsg(null);
    try {
      await api.post("/rooms", {
        building_id: Number(roomForm.building_id),
        room_number: roomForm.room_number.trim(),
        floor: Number(roomForm.floor),
        capacity: Number(roomForm.capacity),
        gender_policy: roomForm.gender_policy,
      });
      setRoomForm((f) => ({ ...f, room_number: "" }));
      setMsg({ type: "success", text: "Đã thêm phòng ký túc xá mới." });
      load();
    } catch (err) {
      setMsg({ type: "error", text: getErrorMessage(err) });
    }
  };

  const handleRunDorm = async () => {
    if (!cycleId) return;
    setMsg(null);
    try {
      const res = await api.post("/matching/dorm/run", {
        cycle_id: cycleId,
        algorithm: algo,
        group_policy: policy,
      });
      setMsg({ type: "success", text: `Đã chạy phân phòng #${res.data.id} (${algoLabel(algo)}) thành công.` });
      await load();
      const det = await api.get(`/matching-runs/${res.data.id}/results`);
      setSelectedRun(det.data);
    } catch (err) {
      setMsg({ type: "error", text: getErrorMessage(err) });
    }
  };

  const inspectRun = async (id: number) => {
    const det = await api.get(`/matching-runs/${id}/results`);
    setSelectedRun(det.data);
  };

  const publishRun = async (id: number) => {
    await api.post(`/matching-runs/${id}/publish`);
    setMsg({ type: "success", text: `Đã công bố kết quả phân phòng #${id}.` });
    load();
  };

  if (loading) return <LoadingState />;

  // Group results by room for clear visualization
  const groupedByRoom: Record<string, { building: string; room: string; capacity: number; students: any[] }> = {};
  if (selectedRun?.dorm_results) {
    for (const r of selectedRun.dorm_results) {
      if (!r.room_number) continue;
      const key = `${r.building_name}__${r.room_number}`;
      if (!groupedByRoom[key]) {
        groupedByRoom[key] = {
          building: r.building_name,
          room: r.room_number,
          capacity: r.capacity || 0,
          students: [],
        };
      }
      groupedByRoom[key].students.push(r);
    }
  }

  return (
    <div className="space-y-6">
      <PageHeader
        title="Quản lý Ký túc xá & Phân phòng"
        subtitle="Hỗ trợ phòng sức chứa 2, 4, 6; chính sách giới tính; nguyện vọng tương hỗ (clique) và Irving Stable Roommates (T7)."
      />
      {msg && <Alert type={msg.type} message={msg.text} />}

      {/* Run matching bar */}
      <div className="card p-5">
        <div className="grid md:grid-cols-4 gap-4 items-end">
          <div>
            <label className="label">Kỳ KTX</label>
            <select className="input" value={cycleId ?? ""} onChange={(e) => setCycleId(Number(e.target.value))}>
              {cycles.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
            </select>
          </div>
          <div>
            <label className="label">Phương pháp</label>
            <select className="input" value={algo} onChange={(e) => setAlgo(e.target.value as any)}>
              <option value="dorm_grouping">Phân nhóm phòng 2/4/6 (Mutual Clique)</option>
              <option value="irving_roommates">Irving Stable Roommates (T7 · Cặp 2 người)</option>
            </select>
          </div>
          <div>
            <label className="label">Quy tắc nhóm 4/6</label>
            <select className="input" value={policy} onChange={(e) => setPolicy(e.target.value)}>
              <option value="clique_mutual">Clique (mọi cặp đều tương hỗ)</option>
              <option value="connected_mutual">Liên thông tương hỗ</option>
              <option value="majority_mutual">Đa số tương hỗ (≥ 50%)</option>
            </select>
          </div>
          <button onClick={handleRunDorm} className="btn-primary py-2.5"><Play className="w-4 h-4" /> Chạy phân phòng</button>
        </div>
      </div>

      {/* Add Building & Room */}
      <div className="grid lg:grid-cols-2 gap-6">
        <form onSubmit={handleAddBuilding} className="card p-5 space-y-3">
          <h2 className="font-semibold text-slate-900">Thêm tòa nhà KTX</h2>
          <div className="grid sm:grid-cols-3 gap-3">
            <input required className="input sm:col-span-2" placeholder="Tên tòa (vd: Tòa C – KTX Nam)" value={buildingForm.name} onChange={(e) => setBuildingForm({ ...buildingForm, name: e.target.value })} />
            <select className="input" value={buildingForm.gender_policy} onChange={(e) => setBuildingForm({ ...buildingForm, gender_policy: e.target.value })}>
              <option value="male">Nam</option>
              <option value="female">Nữ</option>
              <option value="mixed">Hỗn hợp</option>
            </select>
          </div>
          <div className="flex gap-2">
            <input className="input" placeholder="Địa chỉ / Khu" value={buildingForm.address} onChange={(e) => setBuildingForm({ ...buildingForm, address: e.target.value })} />
            <button type="submit" className="btn-primary shrink-0"><Plus className="w-4 h-4" /> Thêm tòa</button>
          </div>
        </form>

        <form onSubmit={handleAddRoom} className="card p-5 space-y-3">
          <h2 className="font-semibold text-slate-900">Thêm phòng (2 / 4 / 6 người)</h2>
          <div className="grid sm:grid-cols-2 gap-3">
            <select
              required
              className="input"
              value={roomForm.building_id}
              onChange={(e) => {
                const b = buildings.find((x) => String(x.id) === e.target.value);
                setRoomForm({ ...roomForm, building_id: e.target.value, gender_policy: b?.gender_policy || "male" });
              }}
            >
              <option value="">Chọn tòa nhà</option>
              {buildings.map((b) => <option key={b.id} value={b.id}>{b.name} ({genderText(b.gender_policy)})</option>)}
            </select>
            <input required className="input" placeholder="Số phòng (vd: A302)" value={roomForm.room_number} onChange={(e) => setRoomForm({ ...roomForm, room_number: e.target.value })} />
          </div>
          <div className="grid grid-cols-4 gap-2">
            <input type="number" min="1" className="input" placeholder="Tầng" value={roomForm.floor} onChange={(e) => setRoomForm({ ...roomForm, floor: e.target.value })} />
            <select className="input" value={roomForm.capacity} onChange={(e) => setRoomForm({ ...roomForm, capacity: e.target.value })}>
              <option value="2">2 chỗ</option>
              <option value="4">4 chỗ</option>
              <option value="6">6 chỗ</option>
            </select>
            <select className="input" value={roomForm.gender_policy} onChange={(e) => setRoomForm({ ...roomForm, gender_policy: e.target.value })}>
              <option value="male">Nam</option>
              <option value="female">Nữ</option>
              <option value="mixed">Hỗn hợp</option>
            </select>
            <button type="submit" className="btn-primary"><Plus className="w-4 h-4" /> Thêm</button>
          </div>
        </form>
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        <div className="card overflow-hidden">
          <div className="p-4 border-b border-slate-200 font-semibold text-slate-900">Tòa nhà & Phòng ({rooms.length} phòng)</div>
          <table className="w-full">
            <thead><tr><th className="th">Tòa</th><th className="th">Phòng</th><th className="th">Sức chứa</th><th className="th">Giới tính</th></tr></thead>
            <tbody>
              {rooms.map((r) => (
                <tr key={r.id}>
                  <td className="td text-xs">{r.building_name}</td>
                  <td className="td font-medium">{r.room_number}</td>
                  <td className="td"><Badge variant="blue">{r.capacity} người</Badge></td>
                  <td className="td">
                    <Badge variant={r.gender_policy === "female" ? "red" : r.gender_policy === "male" ? "indigo" : "slate"}>
                      {genderText(r.gender_policy)}
                    </Badge>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="card overflow-hidden">
          <div className="p-4 border-b border-slate-200 font-semibold text-slate-900">Lịch sử phân phòng</div>
          <table className="w-full">
            <thead><tr><th className="th">#ID</th><th className="th">Thuật toán</th><th className="th">Đã xếp / Chờ</th><th className="th">Thao tác</th></tr></thead>
            <tbody>
              {runs.map((r) => (
                <tr key={r.id}>
                  <td className="td font-mono text-xs">#{r.id}</td>
                  <td className="td text-xs font-medium">{algoLabel(r.algorithm)}</td>
                  <td className="td">{r.metrics?.assigned_count ?? 0} / {r.metrics?.unassigned_count ?? 0}</td>
                  <td className="td flex gap-2">
                    <button onClick={() => inspectRun(r.id)} className="btn-secondary text-xs py-1">Xem</button>
                    {!r.is_published && <button onClick={() => publishRun(r.id)} className="btn-primary text-xs py-1"><Send className="w-3 h-3" /> Công bố</button>}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {selectedRun && (
        <div className="space-y-6">
          {/* Room-by-room visual cards */}
          <div className="card p-5">
            <h2 className="font-semibold text-slate-900 mb-4">
              Sơ đồ phân phòng – Lần chạy #{selectedRun.run.id}
            </h2>
            {selectedRun.dorm_results.some((r: any) => r.has_gender_mismatch) && (
              <Alert
                type="error"
                message="Phát hiện sinh viên có giới tính hiện tại KHÔNG KHỚP với phòng đã xếp (do hồ sơ thay đổi sau khi chạy). Hãy bấm 'Chạy phân phòng' lại để cập nhật kết quả mới."
              />
            )}
            <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
              {Object.values(groupedByRoom).map((g) => (
                <div key={`${g.building}-${g.room}`} className="p-4 rounded-xl border border-slate-200 bg-slate-50">
                  <div className="flex items-center justify-between mb-2">
                    <div>
                      <p className="text-xs text-slate-500">{g.building}</p>
                      <p className="font-bold text-slate-900">Phòng {g.room}</p>
                    </div>
                    <Badge variant={g.students.length >= g.capacity ? "green" : "blue"}>
                      {g.students.length} / {g.capacity} chỗ
                    </Badge>
                  </div>
                  <ul className="space-y-1 text-xs text-slate-700">
                    {g.students.map((st: any) => (
                      <li key={st.id} className={`flex items-center justify-between px-2.5 py-1.5 rounded border ${st.has_gender_mismatch ? "bg-rose-50 border-rose-300 text-rose-800" : "bg-white border-slate-200"}`}>
                        <span className="font-medium">
                          {st.student_name}
                          {st.has_gender_mismatch && " (⚠️ lệch giới tính!)"}
                        </span>
                        <span className={st.has_gender_mismatch ? "text-rose-700 font-semibold" : "text-slate-500"}>
                          {genderText(st.gender)}
                        </span>
                      </li>
                    ))}
                  </ul>
                </div>
              ))}
            </div>
          </div>

          <div className="card overflow-hidden">
            <div className="p-4 border-b border-slate-200 font-semibold text-slate-900">
              Danh sách chi tiết – Lần chạy #{selectedRun.run.id}
            </div>
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead><tr><th className="th">Sinh viên</th><th className="th">Giới tính</th><th className="th">Tòa / Phòng</th><th className="th">Trạng thái</th></tr></thead>
                <tbody>
                  {selectedRun.dorm_results.map((r: any) => (
                    <tr key={r.id}>
                      <td className="td font-medium">{r.student_name} <span className="text-xs text-slate-400">{r.student_code}</span></td>
                      <td className="td">{genderText(r.gender)}</td>
                      <td className="td">{r.room_number ? `${r.building_name} · ${r.room_number} (${r.capacity} chỗ)` : "Chưa xếp"}</td>
                      <td className="td"><Badge variant={r.status === "assigned" ? "green" : "amber"}>{r.status}</Badge></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

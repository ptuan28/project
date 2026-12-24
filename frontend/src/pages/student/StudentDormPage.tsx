import React, { useEffect, useState } from "react";
import { useAuth } from "../../context/AuthContext";
import { api, getErrorMessage } from "../../services/api";
import type { DormCycle, Student } from "../../types";
import { Alert, Badge, LoadingState, PageHeader } from "../../components/UI";

const genderText = (g?: string | null) =>
  g === "male" ? "Nam" : g === "female" ? "Nữ" : g === "mixed" ? "Hỗn hợp" : "Khác";

export const StudentDormPage: React.FC = () => {
  const { user } = useAuth();
  const [cycle, setCycle] = useState<DormCycle | null>(null);
  const [students, setStudents] = useState<Student[]>([]);
  const [prefs, setPrefs] = useState<any[]>([]);
  const [assignments, setAssignments] = useState<any[]>([]);
  const [capacity, setCapacity] = useState<number>(2);
  const [selectedMate, setSelectedMate] = useState<string>("");
  const [onlySameGender, setOnlySameGender] = useState<boolean>(true);
  const [loading, setLoading] = useState(true);
  const [msg, setMsg] = useState<{ type: "success" | "error"; text: string } | null>(null);

  const myGender = user?.student?.gender || "male";

  const load = async () => {
    setLoading(true);
    try {
      const cRes = await api.get("/dorm-cycles");
      const c = cRes.data[0] || null;
      setCycle(c);
      if (c) {
        const [sRes, pRes, aRes] = await Promise.all([
          api.get("/students"),
          api.get("/roommate-preferences", { params: { cycle_id: c.id } }),
          api.get("/room-assignments", { params: { cycle_id: c.id } }),
        ]);
        setStudents(sRes.data.filter((s: Student) => s.id !== user?.student?.id));
        setPrefs(pRes.data);
        setAssignments(aRes.data);
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const submitApp = async () => {
    if (!cycle) return;
    try {
      await api.post("/dorm-applications", { cycle_id: cycle.id, preferred_capacity: capacity, priority: 1 });
      setMsg({ type: "success", text: "Đã gửi đơn đăng ký ký túc xá." });
      load();
    } catch (err) {
      setMsg({ type: "error", text: getErrorMessage(err) });
    }
  };

  const addRoommate = async () => {
    if (!cycle || !selectedMate) return;
    const myCurrent = prefs
      .filter((p) => p.requester_id === user?.student?.id)
      .map((p) => p.target_id);
    const updated = Array.from(new Set([...myCurrent, Number(selectedMate)]));
    try {
      await api.put("/roommate-preferences", {
        cycle_id: cycle.id,
        preferences: updated.map((target_id, i) => ({ target_id, rank: i + 1 })),
      });
      setMsg({ type: "success", text: "Đã lưu nguyện vọng bạn cùng phòng." });
      setSelectedMate("");
      load();
    } catch (err) {
      setMsg({ type: "error", text: getErrorMessage(err) });
    }
  };

  if (loading) return <LoadingState />;

  const candidateStudents = onlySameGender
    ? students.filter((s) => s.gender === myGender)
    : students;

  const latestAssignment = assignments[0] || null;

  return (
    <div className="space-y-6">
      <PageHeader
        title="Ký túc xá & Bạn cùng phòng"
        subtitle={
          cycle
            ? `Kỳ: ${cycle.name} · Giới tính của bạn: ${genderText(myGender)}`
            : "Chưa có kỳ KTX."
        }
      />
      {msg && <Alert type={msg.type} message={msg.text} />}

      <div className="grid lg:grid-cols-2 gap-6">
        <div className="card p-5 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="font-semibold text-slate-900">1. Đăng ký ký túc xá</h2>
            <Badge variant={myGender === "female" ? "red" : "blue"}>
              Giới tính: {genderText(myGender)}
            </Badge>
          </div>
          <div>
            <label className="label">Loại phòng mong muốn</label>
            <select className="input" value={capacity} onChange={(e) => setCapacity(Number(e.target.value))}>
              <option value={2}>Phòng 2 người</option>
              <option value={4}>Phòng 4 người</option>
              <option value={6}>Phòng 6 người</option>
            </select>
          </div>
          <button onClick={submitApp} className="btn-primary">Gửi / Cập nhật đơn đăng ký</button>
        </div>

        <div className="card p-5 space-y-4">
          <div className="flex items-center justify-between gap-2">
            <h2 className="font-semibold text-slate-900">2. Chọn bạn cùng phòng (tương hỗ A↔B)</h2>
            <label className="flex items-center gap-1.5 text-xs text-slate-600 cursor-pointer">
              <input
                type="checkbox"
                checked={onlySameGender}
                onChange={(e) => setOnlySameGender(e.target.checked)}
              />
              Chỉ cùng giới tính
            </label>
          </div>
          <div className="flex gap-2">
            <select className="input" value={selectedMate} onChange={(e) => setSelectedMate(e.target.value)}>
              <option value="">-- Chọn sinh viên --</option>
              {candidateStudents.map((s) => (
                <option key={s.id} value={s.id}>
                  {s.full_name} ({s.student_code} · {genderText(s.gender)})
                </option>
              ))}
            </select>
            <button onClick={addRoommate} className="btn-primary shrink-0">Thêm</button>
          </div>
          <div className="space-y-2">
            {prefs.length === 0 ? (
              <p className="text-xs text-slate-500">Chưa có nguyện vọng bạn cùng phòng.</p>
            ) : (
              prefs.map((p) => (
                <div key={p.id} className="flex items-center justify-between text-sm p-2.5 rounded-lg border border-slate-200 bg-slate-50">
                  <span>{p.requester_name} → {p.target_name}</span>
                  <Badge variant={p.is_mutual ? "green" : "amber"}>
                    {p.is_mutual ? "Tương hỗ" : "Chờ xác nhận"}
                  </Badge>
                </div>
              ))
            )}
          </div>
        </div>
      </div>

      <div className="card p-5 space-y-4">
        <h2 className="font-semibold text-slate-900">3. Kết quả phân phòng</h2>
        {!latestAssignment ? (
          <p className="text-sm text-slate-500">Chưa có kết quả phân phòng.</p>
        ) : (
          <div className={`p-4 rounded-xl border space-y-3 ${latestAssignment.has_gender_mismatch ? "border-rose-300 bg-rose-50/70" : "border-emerald-200 bg-emerald-50/50"}`}>
            {latestAssignment.has_gender_mismatch && (
              <Alert
                type="error"
                message="Giới tính hồ sơ hiện tại của bạn KHÔNG KHỚP với chính sách giới tính của phòng này (kết quả cũ trước khi đổi giới tính). Vui lòng chờ Admin chạy lại phân phòng."
              />
            )}
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <p className="text-xs font-semibold uppercase text-emerald-700">
                  Lần chạy mới nhất (#{latestAssignment.matching_run_id})
                </p>
                <p className="text-lg font-bold text-slate-900 mt-0.5">
                  {latestAssignment.building_name} · Phòng {latestAssignment.room_number}
                </p>
              </div>
              <div className="flex items-center gap-2">
                <Badge variant="blue">Sức chứa: {latestAssignment.capacity} người</Badge>
                <Badge variant={latestAssignment.gender_policy === "female" ? "red" : "indigo"}>
                  Phòng {genderText(latestAssignment.gender_policy)}
                </Badge>
                <Badge variant="green">{latestAssignment.status}</Badge>
              </div>
            </div>
            <div>
              <p className="text-xs font-semibold text-slate-600 uppercase mb-1.5">Bạn cùng phòng:</p>
              {latestAssignment.roommates && latestAssignment.roommates.length > 0 ? (
                <div className="flex flex-wrap gap-2">
                  {latestAssignment.roommates.map((rm: any) => (
                    <span
                      key={rm.student_id}
                      className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-white border border-slate-200 text-xs font-medium text-slate-700"
                    >
                      {rm.full_name} ({rm.student_code} · {genderText(rm.gender)})
                    </span>
                  ))}
                </div>
              ) : (
                <p className="text-xs text-slate-500">Chưa có bạn cùng phòng nào khác trong phòng này.</p>
              )}
            </div>
          </div>
        )}

        {assignments.length > 1 && (
          <div className="pt-2">
            <p className="text-xs font-semibold text-slate-500 uppercase mb-2">Lịch sử phân phòng trước đó</p>
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr>
                    <th className="th">Lần chạy</th>
                    <th className="th">Tòa</th>
                    <th className="th">Phòng</th>
                    <th className="th">Sức chứa</th>
                    <th className="th">Giới tính phòng</th>
                    <th className="th">Trạng thái</th>
                  </tr>
                </thead>
                <tbody>
                  {assignments.map((a) => (
                    <tr key={a.id}>
                      <td className="td font-mono text-xs">#{a.matching_run_id}</td>
                      <td className="td">{a.building_name}</td>
                      <td className="td font-semibold">{a.room_number}</td>
                      <td className="td">{a.capacity} người</td>
                      <td className="td">{genderText(a.gender_policy)}</td>
                      <td className="td"><Badge variant="green">{a.status}</Badge></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

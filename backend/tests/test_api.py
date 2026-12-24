"""Integration tests for FastAPI endpoints, Auth, RBAC, Internship & Dorm workflows."""

from __future__ import annotations

import os
from pathlib import Path

from fastapi.testclient import TestClient

DB_PATH = Path(__file__).resolve().parent.parent / "test_matchhub.db"
if DB_PATH.exists():
    DB_PATH.unlink()

os.environ["DATABASE_URL"] = f"sqlite:///{DB_PATH}"
os.environ["AUTO_SEED"] = "true"

from app.main import app  # noqa: E402


def _auth_header(client: TestClient, email: str, password: str) -> dict[str, str]:
    res = client.post("/api/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200, res.text
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_full_end_to_end_workflows():
    with TestClient(app) as client:
        # 1. Health check
        h = client.get("/api/health")
        assert h.status_code == 200

        # 2. Unauthorized access blocked
        assert client.get("/api/users").status_code == 401
        assert client.post("/api/matching/internship/run", json={"cycle_id": 1, "algorithm": "hospital_residents"}).status_code == 401

        # 3. Login for all 3 roles
        admin_h = _auth_header(client, "admin@matchhub.edu.vn", "Admin@123")
        student_h = _auth_header(client, "student1@matchhub.edu.vn", "Student@123")
        company_h = _auth_header(client, "hr@vng.demo", "Company@123")

        # 4. RBAC strictly enforced at backend
        assert client.get("/api/users", headers=student_h).status_code == 403
        assert client.get("/api/users", headers=company_h).status_code == 403
        assert client.post("/api/matching/internship/run", json={"cycle_id": 1, "algorithm": "hospital_residents"}, headers=student_h).status_code == 403

        # 5. Password hash is NEVER returned
        users_res = client.get("/api/users", headers=admin_h)
        assert users_res.status_code == 200
        assert all("password_hash" not in u for u in users_res.json())

        # 6. Duplicate student preferences rejected
        dup = client.put(
            "/api/student-preferences",
            json={"cycle_id": 1, "preferences": [{"position_id": 1, "rank": 1}, {"position_id": 1, "rank": 2}]},
            headers=student_h,
        )
        assert dup.status_code == 400

        # 7. Run all major matching algorithms & verify results persisted
        for algo in ("hospital_residents", "hopcroft_karp", "hungarian", "gale_shapley", "diversity_milp"):
            r = client.post(
                "/api/matching/internship/run",
                json={"cycle_id": 1, "algorithm": algo, "use_diversity_constraints": algo == "diversity_milp"},
                headers=admin_h,
            )
            assert r.status_code == 200, f"{algo} failed: {r.text}"
            run_data = r.json()
            assert run_data["status"] in ("completed", "infeasible")
            if algo == "hospital_residents":
                assert run_data["metrics"]["blocking_pairs_count"] == 0
                hr_run_id = run_data["id"]

        # 8. Publish HR run & student checks explanation F3
        pub = client.post(f"/api/matching-runs/{hr_run_id}/publish", headers=admin_h)
        assert pub.status_code == 200
        assert pub.json()["is_published"] is True

        ex = client.get(f"/api/matching-runs/{hr_run_id}/explain", headers=student_h)
        assert ex.status_code == 200
        assert "explanations" in ex.json()

        # 9. Dorm workflow: self-roommate rejected, run grouping & Irving
        bad_rm = client.put(
            "/api/roommate-preferences",
            json={"cycle_id": 1, "preferences": [{"target_id": 1, "rank": 1}]},
            headers=student_h,
        )
        assert bad_rm.status_code == 400

        for d_algo in ("dorm_grouping", "irving_roommates"):
            dr = client.post(
                "/api/matching/dorm/run",
                json={"cycle_id": 1, "algorithm": d_algo},
                headers=admin_h,
            )
            assert dr.status_code == 200, f"{d_algo} failed: {dr.text}"

        # 10. Algorithm labs T4, T5, T6, T7
        assert client.get("/api/algorithms/lab/t4-manipulation").status_code == 200
        assert client.get("/api/algorithms/lab/t5-rural-hospitals?cycle_id=1").status_code == 200
        assert client.post("/api/algorithms/lab/t6-rotations").status_code == 200
        assert client.post("/api/algorithms/lab/t7-roommates-demo").status_code == 200

        # 11. Statistics overview
        st = client.get("/api/statistics/overview", headers=admin_h)
        assert st.status_code == 200
        assert st.json()["counts"]["students"] >= 16

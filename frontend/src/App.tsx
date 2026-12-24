import React from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { DashboardLayout } from "./components/Layout";
import { ProtectedRoute } from "./components/ProtectedRoute";
import { LandingPage } from "./pages/LandingPage";
import { LoginPage } from "./pages/LoginPage";
import { RegisterPage } from "./pages/RegisterPage";
import { AdminDashboard } from "./pages/admin/AdminDashboard";
import { AdminStudentsPage } from "./pages/admin/AdminStudentsPage";
import { AdminCompaniesPage } from "./pages/admin/AdminCompaniesPage";
import { AdminInternshipsPage } from "./pages/admin/AdminInternshipsPage";
import { AdminMatchingPage } from "./pages/admin/AdminMatchingPage";
import { AdminAlgorithmsPage } from "./pages/admin/AdminAlgorithmsPage";
import { AdminDormPage } from "./pages/admin/AdminDormPage";
import { AdminReportsPage } from "./pages/admin/AdminReportsPage";
import { StudentDashboard } from "./pages/student/StudentDashboard";
import { StudentProfilePage } from "./pages/student/StudentProfilePage";
import { StudentPositionsPage } from "./pages/student/StudentPositionsPage";
import { StudentPreferencesPage } from "./pages/student/StudentPreferencesPage";
import { StudentResultsPage } from "./pages/student/StudentResultsPage";
import { StudentDormPage } from "./pages/student/StudentDormPage";
import { CompanyDashboard } from "./pages/company/CompanyDashboard";
import { CompanyProfilePage } from "./pages/company/CompanyProfilePage";
import { CompanyPositionsPage } from "./pages/company/CompanyPositionsPage";
import { CompanyCandidatesPage } from "./pages/company/CompanyCandidatesPage";
import { CompanyResultsPage } from "./pages/company/CompanyResultsPage";

const wrap = (roles: ("admin" | "student" | "company")[], el: React.ReactNode) => (
  <ProtectedRoute allowedRoles={roles}>
    <DashboardLayout>{el}</DashboardLayout>
  </ProtectedRoute>
);

export function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />

        {/* Admin */}
        <Route path="/admin" element={wrap(["admin"], <AdminDashboard />)} />
        <Route path="/admin/students" element={wrap(["admin"], <AdminStudentsPage />)} />
        <Route path="/admin/companies" element={wrap(["admin"], <AdminCompaniesPage />)} />
        <Route path="/admin/internships" element={wrap(["admin"], <AdminInternshipsPage />)} />
        <Route path="/admin/matching" element={wrap(["admin"], <AdminMatchingPage />)} />
        <Route path="/admin/algorithms" element={wrap(["admin"], <AdminAlgorithmsPage />)} />
        <Route path="/admin/dorm" element={wrap(["admin"], <AdminDormPage />)} />
        <Route path="/admin/reports" element={wrap(["admin"], <AdminReportsPage />)} />

        {/* Student */}
        <Route path="/student" element={wrap(["student"], <StudentDashboard />)} />
        <Route path="/student/profile" element={wrap(["student"], <StudentProfilePage />)} />
        <Route path="/student/positions" element={wrap(["student"], <StudentPositionsPage />)} />
        <Route path="/student/preferences" element={wrap(["student"], <StudentPreferencesPage />)} />
        <Route path="/student/results" element={wrap(["student"], <StudentResultsPage />)} />
        <Route path="/student/dorm" element={wrap(["student"], <StudentDormPage />)} />

        {/* Company */}
        <Route path="/company" element={wrap(["company"], <CompanyDashboard />)} />
        <Route path="/company/profile" element={wrap(["company"], <CompanyProfilePage />)} />
        <Route path="/company/positions" element={wrap(["company"], <CompanyPositionsPage />)} />
        <Route path="/company/candidates" element={wrap(["company"], <CompanyCandidatesPage />)} />
        <Route path="/company/results" element={wrap(["company"], <CompanyResultsPage />)} />

        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;

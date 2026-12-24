import React from "react";
import { Navigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import type { Role } from "../types";
import { LoadingState } from "./UI";

export const ProtectedRoute: React.FC<{
  allowedRoles: Role[];
  children: React.ReactNode;
}> = ({ allowedRoles, children }) => {
  const { user, loading } = useAuth();
  if (loading) return <LoadingState label="Đang xác thực..." />;
  if (!user) return <Navigate to="/login" replace />;
  if (!allowedRoles.includes(user.role)) {
    const dest = user.role === "admin" ? "/admin" : user.role === "student" ? "/student" : "/company";
    return <Navigate to={dest} replace />;
  }
  return <>{children}</>;
};

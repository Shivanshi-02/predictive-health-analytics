import React from "react";
import { Navigate } from "react-router-dom";
import { useAuth } from "../AuthContext";
import type { Role } from "../types";

interface Props {
  children: React.ReactNode;
  roles?: Role[];
}

export const ProtectedRoute: React.FC<Props> = ({ children, roles }) => {
  const { user } = useAuth();

  if (!user) {
    return <Navigate to="/login" replace />;
  }

  if (roles && !roles.includes(user.role)) {
    return <Navigate to="/predict" replace />;
  }

  return <>{children}</>;
};


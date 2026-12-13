import { Navigate, createBrowserRouter } from "react-router-dom";

import { ProtectedLayout } from "../layouts/ProtectedLayout";
import { PublicLayout } from "../layouts/PublicLayout";
import { DashboardPage } from "../pages/DashboardPage";
import { LoginPage } from "../pages/LoginPage";
import { RegisterPage } from "../pages/RegisterPage";
import { getStoredToken } from "../services/apiClient";

function HomeRedirect(): JSX.Element {
  return <Navigate to={getStoredToken() ? "/dashboard" : "/login"} replace />;
}

function NotFoundRedirect(): JSX.Element {
  return <Navigate to={getStoredToken() ? "/dashboard" : "/login"} replace />;
}

export const router = createBrowserRouter([
  {
    path: "/",
    element: <HomeRedirect />,
  },
  {
    element: <PublicLayout />,
    children: [
      {
        path: "/login",
        element: <LoginPage />,
      },
      {
        path: "/register",
        element: <RegisterPage />,
      },
    ],
  },
  {
    element: <ProtectedLayout />,
    children: [
      {
        path: "/dashboard",
        element: <DashboardPage />,
      },
    ],
  },
  {
    path: "*",
    element: <NotFoundRedirect />,
  },
]);
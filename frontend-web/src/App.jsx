import { Navigate, Route, Routes } from "react-router-dom";

import AdminRoute from "./components/AdminRoute.jsx";
import ProtectedRoute from "./components/ProtectedRoute.jsx";
import Dashboard from "./pages/Dashboard.jsx";
import ForgotPasswordPage from "./pages/ForgotPasswordPage.jsx";
import HomePage from "./pages/HomePage.jsx";
import { PrivacyPage, TermsPage } from "./pages/LegalPages.jsx";
import RegisterPage from "./pages/RegisterPage.jsx";
import ResetPasswordPage from "./pages/ResetPasswordPage.jsx";
import UserAccountPage from "./pages/UserAccountPage.jsx";
import UserDiseaseInfoPage from "./pages/UserDiseaseInfoPage.jsx";
import ScanUploadPage from "./pages/ScanUploadPage.jsx";
import UserLogin from "./pages/UserLogin.jsx";
import TriageDashboardPage from "./pages/TriageDashboardPage.jsx";

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<HomePage />} />
      <Route path="/login" element={<UserLogin />} />
      <Route
        path="/admin/login"
        element={<Navigate to="/login" replace />}
      />
      <Route path="/register" element={<RegisterPage />} />
      <Route path="/terms" element={<TermsPage />} />
      <Route path="/privacy" element={<PrivacyPage />} />
      <Route path="/triage" element={<TriageDashboardPage />} />
      <Route path="/forgot-password" element={<ForgotPasswordPage />} />
      <Route path="/reset-password" element={<ResetPasswordPage />} />
      <Route
        path="/scan"
        element={
          <ProtectedRoute>
            <ScanUploadPage />
          </ProtectedRoute>
        }
      />
      <Route
        path="/account"
        element={
          <ProtectedRoute>
            <UserAccountPage />
          </ProtectedRoute>
        }
      />
      <Route
        path="/disease-info"
        element={
          <ProtectedRoute>
            <UserDiseaseInfoPage />
          </ProtectedRoute>
        }
      />

      <Route
        path="/admin"
        element={
          <AdminRoute>
            <Dashboard />
          </AdminRoute>
        }
      />

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}

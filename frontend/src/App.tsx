import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { ThemeProvider, CssBaseline } from "@mui/material";

import theme from "./theme/theme";
import AppLayout from "./components/layout/AppLayout";
import Dashboard from "./pages/Dashboard";
import LoginPage from "./features/auth/LoginPage";
import ProjectsPage from "./features/projects/ProjectsPage";
import ProjectDetailsPage from "./features/projects/ProjectDetailsPage";
import CreateIssuePage from "./features/issues/CreateIssuePage";
import ProtectedRoute from "./routes/ProtectedRoute";
import { AuthProvider } from "./features/auth/AuthContext";

function App() {
  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />

      <BrowserRouter>
        <AuthProvider>
          <Routes>
            <Route path="/login" element={<LoginPage />} />

            <Route element={<ProtectedRoute />}>
              <Route element={<AppLayout />}>
                <Route path="/" element={<Dashboard />} />
                <Route path="/projects" element={<ProjectsPage />} />
                <Route
                  path="/projects/:projectId"
                  element={<ProjectDetailsPage />}
                />
                <Route
                  path="/projects/:projectId/issues/new"
                  element={<CreateIssuePage />}
                />
                <Route
                  path="/board"
                  element={<h2>Kanban Board – Coming next</h2>}
                />
                <Route
                  path="/settings"
                  element={<h2>Settings – Coming next</h2>}
                />
              </Route>
            </Route>

            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </AuthProvider>
      </BrowserRouter>
    </ThemeProvider>
  );
}

export default App;
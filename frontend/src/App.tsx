import { useEffect } from "react";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { useAuthStore } from "./store/authStore";
import Login from "./pages/Login";
import Register from "./pages/Register";
import Dashboard from "./pages/Dashboard";
import DataUpload from "./pages/DataUpload";
import DataVisualization from "./pages/DataVisualization";
import RasterVisualization from "./pages/RasterVisualization";
import ProtectedRoute from "./components/ProtectedRoute";
import Navbar from "./components/Navbar";

function App() {
  const { loadFromStorage } = useAuthStore();

  useEffect(() => {
    loadFromStorage();
  }, [loadFromStorage]);

  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />

        <Route
          element={
            <div className="min-h-screen bg-gray-50">
              <Navbar />
              <div className="container mx-auto">
                <ProtectedRoute />
              </div>
            </div>
          }
        >
          <Route path="/" element={<Dashboard />} />
          <Route path="/data/upload" element={<DataUpload />} />
          <Route path="/data/view/:uploadId" element={<DataVisualization />} />
          <Route
            path="/raster/view/:uploadId"
            element={<RasterVisualization />}
          />
        </Route>

        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;

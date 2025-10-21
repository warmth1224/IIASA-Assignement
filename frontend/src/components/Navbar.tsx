import { Link } from "react-router-dom";
import { useAuthStore } from "../store/authStore";

export default function Navbar() {
  const { user, logout } = useAuthStore();

  if (!user) return null;

  return (
    <nav className="bg-blue-600 text-white shadow-lg">
      <div className="container mx-auto px-4 py-4 flex justify-between items-center">
        <Link to="/" className="text-2xl font-bold">
          🌍 Climate Data Platform
        </Link>

        <div className="flex gap-6 items-center">
          <Link to="/" className="hover:text-blue-200">
            Dashboard
          </Link>
          <Link to="/data/upload" className="hover:text-blue-200">
            Upload Data
          </Link>
          <div className="flex items-center gap-4">
            <span className="text-sm">{user.username}</span>
            <button
              onClick={logout}
              className="bg-red-500 px-4 py-2 rounded hover:bg-red-600"
            >
              Logout
            </button>
          </div>
        </div>
      </div>
    </nav>
  );
}

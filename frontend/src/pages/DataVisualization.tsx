import { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend,
} from "chart.js";
import { Line, Bar } from "react-chartjs-2";
import { dataApi } from "../api/data";

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend
);

export default function DataVisualization() {
  const { uploadId } = useParams<{ uploadId: string }>();
  const [preview, setPreview] = useState<any>(null);
  const [stats, setStats] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [chartType, setChartType] = useState<"line" | "bar">("line");
  const [selectedColumn, setSelectedColumn] = useState("");

  useEffect(() => {
    const loadData = async () => {
      if (!uploadId) return;

      try {
        const [previewData, statsData] = await Promise.all([
          dataApi.getPreview(parseInt(uploadId)),
          dataApi.getStatistics(parseInt(uploadId)),
        ]);

        setPreview(previewData);
        setStats(statsData);

        // Auto-select first numeric column
        const numericCols = Object.keys(statsData.statistics);
        if (numericCols.length > 0) {
          setSelectedColumn(numericCols[0]);
        }
      } catch (err: any) {
        setError("Failed to load data");
        console.error(err);
      } finally {
        setLoading(false);
      }
    };

    loadData();
  }, [uploadId]);

  if (loading) return <div className="text-center py-12">Loading...</div>;
  if (error)
    return <div className="text-center py-12 text-red-600">{error}</div>;
  if (!preview) return null;

  const numericCols = Object.keys(stats?.statistics || {});
  const data = stats?.statistics[selectedColumn] || {};

  const chartData = {
    labels: ["Min", "Mean", "Median", "Max"],
    datasets: [
      {
        label: selectedColumn,
        data: [data.min || 0, data.mean || 0, data["50%"] || 0, data.max || 0],
        borderColor: "#3b82f6",
        backgroundColor: "rgba(59, 130, 246, 0.1)",
        borderWidth: 2,
        fill: chartType === "line",
      },
    ],
  };

  return (
    <div className="py-8">
      <Link to="/" className="text-blue-600 hover:underline mb-4 inline-block">
        ← Back to Dashboard
      </Link>

      <div className="bg-white rounded-lg shadow-lg p-6 mb-8">
        <h1 className="text-3xl font-bold mb-2">{preview.total_rows} rows</h1>
        <p className="text-gray-600">
          {preview.columns.length} columns | Last updated{" "}
          {new Date().toLocaleDateString()}
        </p>
      </div>

      {/* Data Quality Report */}
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-6 mb-8">
        <h2 className="text-xl font-bold mb-4">📋 Data Quality Report</h2>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="bg-white p-4 rounded">
            <p className="text-sm text-gray-600">Total Rows</p>
            <p className="text-2xl font-bold">{preview.total_rows}</p>
          </div>
          <div className="bg-white p-4 rounded">
            <p className="text-sm text-gray-600">Columns</p>
            <p className="text-2xl font-bold">{preview.columns.length}</p>
          </div>
          <div className="bg-white p-4 rounded">
            <p className="text-sm text-gray-600">Data Types</p>
            <p className="text-lg font-bold">
              {Object.keys(preview.data_types).length}
            </p>
          </div>
          <div className="bg-white p-4 rounded">
            <p className="text-sm text-gray-600">Missing %</p>
            <p className="text-lg font-bold">
              {(
                ((preview.data_quality_report.missing_values || {})[
                  Object.keys(
                    preview.data_quality_report.missing_values || {}
                  )[0]
                ] /
                  preview.total_rows) *
                  100 || 0
              ).toFixed(1)}
              %
            </p>
          </div>
        </div>
      </div>

      {/* Cleaning Steps */}
      <div className="bg-green-50 border border-green-200 rounded-lg p-6 mb-8">
        <h2 className="text-xl font-bold mb-4">✨ Applied Cleaning Steps</h2>
        <ul className="space-y-2">
          {(preview.data_quality_report.cleaning_steps || []).map(
            (step: string, idx: number) => (
              <li key={idx} className="text-sm text-gray-700">
                ✓ {step}
              </li>
            )
          )}
        </ul>
      </div>

      {/* Visualization */}
      {numericCols.length > 0 && (
        <div className="bg-white rounded-lg shadow-lg p-6 mb-8">
          <h2 className="text-2xl font-bold mb-4">📊 Data Visualization</h2>

          <div className="mb-6 space-y-4">
            <div>
              <label className="block text-gray-700 font-medium mb-2">
                Select Column
              </label>
              <select
                value={selectedColumn}
                onChange={(e) => setSelectedColumn(e.target.value)}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                {numericCols.map((col) => (
                  <option key={col} value={col}>
                    {col}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-gray-700 font-medium mb-2">
                Chart Type
              </label>
              <div className="flex gap-2">
                {["line", "bar"].map((type) => (
                  <button
                    key={type}
                    onClick={() => setChartType(type as "line" | "bar")}
                    className={`px-4 py-2 rounded font-medium ${
                      chartType === type
                        ? "bg-blue-600 text-white"
                        : "bg-gray-200 text-gray-800 hover:bg-gray-300"
                    }`}
                  >
                    {type === "line" ? "📈 Line" : "📊 Bar"}
                  </button>
                ))}
              </div>
            </div>
          </div>

          <div className="bg-gray-50 p-4 rounded-lg">
            {chartType === "line" ? (
              <Line data={chartData} options={{ responsive: true }} />
            ) : (
              <Bar data={chartData} options={{ responsive: true }} />
            )}
          </div>
        </div>
      )}

      {/* Statistics */}
      <div className="bg-white rounded-lg shadow-lg p-6 mb-8">
        <h2 className="text-2xl font-bold mb-4">📈 Statistics</h2>
        {numericCols.length > 0 ? (
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {data && (
              <>
                <div className="bg-blue-50 p-4 rounded">
                  <p className="text-sm text-gray-600">Count</p>
                  <p className="text-2xl font-bold">{data.count}</p>
                </div>
                <div className="bg-blue-50 p-4 rounded">
                  <p className="text-sm text-gray-600">Mean</p>
                  <p className="text-2xl font-bold">{data.mean?.toFixed(2)}</p>
                </div>
                <div className="bg-blue-50 p-4 rounded">
                  <p className="text-sm text-gray-600">Std Dev</p>
                  <p className="text-2xl font-bold">{data.std?.toFixed(2)}</p>
                </div>
                <div className="bg-blue-50 p-4 rounded">
                  <p className="text-sm text-gray-600">Min</p>
                  <p className="text-2xl font-bold">{data.min?.toFixed(2)}</p>
                </div>
                <div className="bg-blue-50 p-4 rounded">
                  <p className="text-sm text-gray-600">25%</p>
                  <p className="text-2xl font-bold">
                    {data["25%"]?.toFixed(2)}
                  </p>
                </div>
                <div className="bg-blue-50 p-4 rounded">
                  <p className="text-sm text-gray-600">Median</p>
                  <p className="text-2xl font-bold">
                    {data["50%"]?.toFixed(2)}
                  </p>
                </div>
                <div className="bg-blue-50 p-4 rounded">
                  <p className="text-sm text-gray-600">75%</p>
                  <p className="text-2xl font-bold">
                    {data["75%"]?.toFixed(2)}
                  </p>
                </div>
                <div className="bg-blue-50 p-4 rounded">
                  <p className="text-sm text-gray-600">Max</p>
                  <p className="text-2xl font-bold">{data.max?.toFixed(2)}</p>
                </div>
              </>
            )}
          </div>
        ) : (
          <p className="text-gray-600">
            No numeric columns to display statistics
          </p>
        )}
      </div>

      {/* Data Preview Table */}
      <div className="bg-white rounded-lg shadow-lg p-6">
        <h2 className="text-2xl font-bold mb-4">📋 Data Preview</h2>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead className="bg-gray-100">
              <tr>
                {preview.columns.map((col: string) => (
                  <th key={col} className="px-4 py-2 text-left font-medium">
                    {col}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {preview.rows.slice(0, 10).map((row: any, idx: number) => (
                <tr key={idx} className="border-t hover:bg-gray-50">
                  {preview.columns.map((col: string) => (
                    <td key={`${idx}-${col}`} className="px-4 py-2">
                      {String(row[col] || "").substring(0, 50)}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
          <p className="text-sm text-gray-600 mt-4">
            Showing {Math.min(10, preview.rows.length)} of {preview.total_rows}{" "}
            rows
          </p>
        </div>
      </div>
    </div>
  );
}

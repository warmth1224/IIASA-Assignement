import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useDataStore } from "../store/dataStore";
import { dataApi } from "../api/data";
import { rasterApi } from "../api/raster";

export default function DataUpload() {
  const navigate = useNavigate();
  const { addDataUpload, addRasterUpload } = useDataStore();
  const [dragActive, setDragActive] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [rasterUrl, setRasterUrl] = useState("");
  const [uploadType, setUploadType] = useState<"csv" | "raster">("csv");

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  };

  const handleDrop = async (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      await uploadCsvFile(e.dataTransfer.files[0]);
    }
  };

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      await uploadCsvFile(e.target.files[0]);
    }
  };

  const uploadCsvFile = async (file: File) => {
    setError("");
    setLoading(true);

    try {
      const upload = await dataApi.uploadFile(file);
      addDataUpload(upload);
      setError("");
      setTimeout(() => {
        navigate(`/data/view/${upload.id}`);
      }, 500);
    } catch (err: any) {
      setError(err.response?.data?.detail || "Failed to upload file");
    } finally {
      setLoading(false);
    }
  };

  const handleRasterUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!rasterUrl.trim()) {
      setError("Please enter a valid URL");
      return;
    }

    setError("");
    setLoading(true);

    try {
      const upload = await rasterApi.uploadFile(rasterUrl);
      addRasterUpload(upload);
      setRasterUrl("");
      setTimeout(() => {
        navigate(`/raster/view/${upload.id}`);
      }, 500);
    } catch (err: any) {
      setError(err.response?.data?.detail || "Failed to upload raster file");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="py-8 max-w-4xl mx-auto">
      <h1 className="text-3xl font-bold mb-8">Upload Data</h1>

      {/* Upload Type Tabs */}
      <div className="flex gap-4 mb-8">
        <button
          onClick={() => setUploadType("csv")}
          className={`px-6 py-3 font-medium rounded-lg ${
            uploadType === "csv"
              ? "bg-blue-600 text-white"
              : "bg-gray-200 text-gray-800 hover:bg-gray-300"
          }`}
        >
          📊 CSV Data
        </button>
        <button
          onClick={() => setUploadType("raster")}
          className={`px-6 py-3 font-medium rounded-lg ${
            uploadType === "raster"
              ? "bg-green-600 text-white"
              : "bg-gray-200 text-gray-800 hover:bg-gray-300"
          }`}
        >
          🗺️ Raster Data (NetCDF/GeoTIFF)
        </button>
      </div>

      {error && (
        <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded mb-6">
          {error}
        </div>
      )}

      {/* CSV Upload */}
      {uploadType === "csv" && (
        <div className="bg-white rounded-lg shadow-lg p-8">
          <div
            onDragEnter={handleDrag}
            onDragLeave={handleDrag}
            onDragOver={handleDrag}
            onDrop={handleDrop}
            className={`border-2 border-dashed rounded-lg p-12 text-center cursor-pointer transition ${
              dragActive ? "border-blue-600 bg-blue-50" : "border-gray-300"
            }`}
          >
            <div className="mb-4 text-4xl">📁</div>
            <h2 className="text-xl font-bold mb-2">
              Drag and drop your CSV file here
            </h2>
            <p className="text-gray-600 mb-4">or</p>
            <label className="inline-block bg-blue-600 text-white px-6 py-3 rounded-lg hover:bg-blue-700 cursor-pointer font-medium">
              Browse Files
              <input
                type="file"
                accept=".csv,.txt"
                onChange={handleFileChange}
                disabled={loading}
                className="hidden"
              />
            </label>
            <p className="text-sm text-gray-500 mt-4">
              Supported formats: CSV, TXT (max 50MB)
            </p>
          </div>

          {/* Data Cleaning Info */}
          <div className="mt-8 bg-blue-50 border-l-4 border-blue-600 p-4">
            <h3 className="font-bold text-blue-900 mb-2">
              ✨ Automatic Data Cleaning
            </h3>
            <ul className="text-sm text-blue-800 space-y-1">
              <li>✓ Detects and fixes missing headers</li>
              <li>✓ Standardizes date formats</li>
              <li>✓ Normalizes mixed units</li>
              <li>✓ Handles missing values with forward-fill</li>
              <li>✓ Removes duplicate rows</li>
              <li>✓ Generates data quality reports</li>
            </ul>
          </div>
        </div>
      )}

      {/* Raster Upload */}
      {uploadType === "raster" && (
        <div className="bg-white rounded-lg shadow-lg p-8">
          <form onSubmit={handleRasterUpload} className="space-y-6">
            <div>
              <label className="block text-gray-700 font-medium mb-2">
                Raster File URL
              </label>
              <p className="text-sm text-gray-600 mb-3">
                Provide a URL to a NetCDF (.nc) or GeoTIFF (.tif) file
              </p>
              <input
                type="url"
                value={rasterUrl}
                onChange={(e) => setRasterUrl(e.target.value)}
                placeholder="https://s3.iiasa.ac.at/accelerator-prod/demo/user-uploads/sample_raster.nc"
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-green-500"
                required
              />
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full bg-green-600 text-white font-medium py-3 rounded-lg hover:bg-green-700 disabled:opacity-50"
            >
              {loading ? "Uploading..." : "Upload Raster Data"}
            </button>
          </form>

          {/* Raster Info */}
          <div className="mt-8 bg-green-50 border-l-4 border-green-600 p-4">
            <h3 className="font-bold text-green-900 mb-2">
              🗺️ Raster Data Support
            </h3>
            <ul className="text-sm text-green-800 space-y-1">
              <li>✓ NetCDF (.nc) files with multiple temporal layers</li>
              <li>✓ GeoTIFF (.tif) spatial data</li>
              <li>✓ Extract and visualize individual bands/layers</li>
              <li>✓ Compare multiple layers or time steps</li>
              <li>✓ Extract time series for specific points</li>
            </ul>
          </div>
        </div>
      )}

      {loading && (
        <div className="mt-6 p-4 bg-blue-100 border border-blue-400 rounded text-blue-800">
          Processing your file... This may take a moment.
        </div>
      )}
    </div>
  );
}

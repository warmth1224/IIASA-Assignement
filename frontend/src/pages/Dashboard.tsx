import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { useDataStore, DataUpload, RasterUpload } from "../store/dataStore";
import { dataApi } from "../api/data";
import { rasterApi } from "../api/raster";

export default function Dashboard() {
  const { dataUploads, rasterUploads, setDataUploads, setRasterUploads } =
    useDataStore();
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const loadData = async () => {
      try {
        const [data, raster] = await Promise.all([
          dataApi.listUploads(),
          rasterApi.listUploads(),
        ]);
        setDataUploads(data);
        setRasterUploads(raster);
      } catch (err: any) {
        setError("Failed to load data");
        console.error(err);
      } finally {
        setLoading(false);
      }
    };

    loadData();
  }, [setDataUploads, setRasterUploads]);

  if (loading) {
    return <div className="text-center py-12">Loading...</div>;
  }

  return (
    <div className="py-8">
      <div className="mb-12">
        <h1 className="text-4xl font-bold mb-4">🌍 Climate Data Platform</h1>
        <p className="text-gray-600 mb-6">
          Upload, process, and visualize climate and time-series data with
          advanced analytics
        </p>
        <Link
          to="/data/upload"
          className="inline-block bg-blue-600 text-white px-6 py-3 rounded-lg hover:bg-blue-700 font-medium"
        >
          + Upload New Data
        </Link>
      </div>

      {error && (
        <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded mb-6">
          {error}
        </div>
      )}

      {/* Data Uploads Section */}
      <div className="bg-white rounded-lg shadow-lg p-6 mb-8">
        <h2 className="text-2xl font-bold mb-4">📊 Tabular Data Uploads</h2>

        {dataUploads.length === 0 ? (
          <p className="text-gray-500">
            No data uploads yet. Start by uploading a CSV file.
          </p>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {dataUploads.map((upload) => (
              <div
                key={upload.id}
                className="border rounded-lg p-4 hover:shadow-lg transition"
              >
                <h3 className="font-bold text-lg mb-2 truncate">
                  {upload.filename}
                </h3>
                <div className="text-sm text-gray-600 mb-4 space-y-1">
                  <p>Rows: {upload.row_count}</p>
                  <p>Columns: {upload.columns.length}</p>
                  <p>Size: {(upload.file_size / 1024).toFixed(2)} KB</p>
                </div>
                <Link
                  to={`/data/view/${upload.id}`}
                  className="inline-block bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700 text-sm font-medium"
                >
                  View Details
                </Link>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Raster Uploads Section */}
      <div className="bg-white rounded-lg shadow-lg p-6">
        <h2 className="text-2xl font-bold mb-4">🗺️ Raster Data Uploads</h2>

        {rasterUploads.length === 0 ? (
          <p className="text-gray-500">
            No raster data uploads yet. Upload a NetCDF or GeoTIFF file to
            visualize spatial data.
          </p>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {rasterUploads.map((upload) => (
              <div
                key={upload.id}
                className="border rounded-lg p-4 hover:shadow-lg transition"
              >
                <h3 className="font-bold text-lg mb-2 truncate">
                  {upload.filename}
                </h3>
                <div className="text-sm text-gray-600 mb-4 space-y-1">
                  <p>Layers: {upload.layers.length}</p>
                  <p>
                    Size: {(upload.file_size / (1024 * 1024)).toFixed(2)} MB
                  </p>
                </div>
                <Link
                  to={`/raster/view/${upload.id}`}
                  className="inline-block bg-green-600 text-white px-4 py-2 rounded hover:bg-green-700 text-sm font-medium"
                >
                  View Map
                </Link>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

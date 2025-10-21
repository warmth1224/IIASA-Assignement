import { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import { MapContainer, TileLayer, ImageOverlay } from "react-leaflet";
import L from "leaflet";
import { rasterApi } from "../api/raster";

export default function RasterVisualization() {
  const { uploadId } = useParams<{ uploadId: string }>();
  const [metadata, setMetadata] = useState<any>(null);
  const [layerData, setLayerData] = useState<any>(null);
  const [selectedLayer, setSelectedLayer] = useState<string>("");
  const [timeIndex, setTimeIndex] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [heatmapUrl, setHeatmapUrl] = useState<string>("");

  useEffect(() => {
    const loadMetadata = async () => {
      if (!uploadId) return;

      try {
        const meta = await rasterApi.getMetadata(parseInt(uploadId));
        setMetadata(meta);

        if (meta.layers && meta.layers.length > 0) {
          setSelectedLayer(meta.layers[0].name);
        }
      } catch (err: any) {
        setError("Failed to load raster metadata");
        console.error(err);
      } finally {
        setLoading(false);
      }
    };

    loadMetadata();
  }, [uploadId]);

  useEffect(() => {
    const loadLayerData = async () => {
      if (!uploadId || !selectedLayer) return;

      try {
        const data = await rasterApi.getLayerData(
          parseInt(uploadId),
          selectedLayer,
          timeIndex
        );
        setLayerData(data);

        // Generate heatmap visualization
        generateHeatmap(data);
      } catch (err: any) {
        console.error("Failed to load layer data:", err);
      }
    };

    loadLayerData();
  }, [uploadId, selectedLayer, timeIndex]);

  const generateHeatmap = (data: any) => {
    if (!data.data || !Array.isArray(data.data)) return;

    const canvas = document.createElement("canvas");
    const width = data.shape?.[1] || 100;
    const height = data.shape?.[0] || 100;

    canvas.width = width;
    canvas.height = height;

    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const imageData = ctx.createImageData(width, height);
    const min = data.statistics.min;
    const max = data.statistics.max;
    const range = max - min || 1;

    let pixelIndex = 0;
    const flatData = data.data.flat();

    for (let i = 0; i < flatData.length && i < width * height * 4; i++) {
      const value = flatData[Math.floor(i / 4)];
      const normalized = (value - min) / range;

      // Create colormap (blue to red)
      let r, g, b;
      if (normalized < 0.5) {
        r = 0;
        g = Math.floor(normalized * 2 * 255);
        b = 255;
      } else {
        r = Math.floor((normalized - 0.5) * 2 * 255);
        g = 255 - Math.floor((normalized - 0.5) * 2 * 255);
        b = 0;
      }

      imageData.data[pixelIndex++] = r;
      imageData.data[pixelIndex++] = g;
      imageData.data[pixelIndex++] = b;
      imageData.data[pixelIndex++] = 255;
    }

    ctx.putImageData(imageData, 0, 0);
    setHeatmapUrl(canvas.toDataURL());
  };

  if (loading) return <div className="text-center py-12">Loading...</div>;
  if (error)
    return <div className="text-center py-12 text-red-600">{error}</div>;

  const bounds = metadata?.bounds || {
    minx: -180,
    maxx: 180,
    miny: -90,
    maxy: 90,
  };
  const leafletBounds = L.latLngBounds(
    [bounds.miny, bounds.minx],
    [bounds.maxy, bounds.maxx]
  );

  return (
    <div className="py-8">
      <Link to="/" className="text-blue-600 hover:underline mb-4 inline-block">
        ← Back to Dashboard
      </Link>

      {/* Metadata */}
      <div className="bg-white rounded-lg shadow-lg p-6 mb-8">
        <h1 className="text-3xl font-bold mb-2">{metadata?.filename}</h1>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm text-gray-600">
          <div>
            <p className="font-medium">Layers</p>
            <p>{metadata?.layers?.length || 0}</p>
          </div>
          <div>
            <p className="font-medium">CRS</p>
            <p>{metadata?.metadata?.attributes?.crs_wkt || "Unknown"}</p>
          </div>
          <div>
            <p className="font-medium">Bounds</p>
            <p>
              {bounds.minx?.toFixed(2)}, {bounds.miny?.toFixed(2)}
            </p>
          </div>
          <div>
            <p className="font-medium">Uploaded</p>
            <p>{new Date(metadata?.uploaded_at).toLocaleDateString()}</p>
          </div>
        </div>
      </div>

      {/* Controls */}
      <div className="bg-white rounded-lg shadow-lg p-6 mb-8">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <label className="block text-gray-700 font-medium mb-2">
              Select Layer
            </label>
            <select
              value={selectedLayer}
              onChange={(e) => {
                setSelectedLayer(e.target.value);
                setTimeIndex(0);
              }}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              {metadata?.layers?.map((layer: any) => (
                <option key={layer.name} value={layer.name}>
                  {layer.name} - {layer.units}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-gray-700 font-medium mb-2">
              Time Index
            </label>
            <input
              type="number"
              value={timeIndex}
              onChange={(e) =>
                setTimeIndex(Math.max(0, parseInt(e.target.value) || 0))
              }
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              min="0"
            />
          </div>
        </div>
      </div>

      {/* Map and Heatmap */}
      <div className="bg-white rounded-lg shadow-lg p-6 mb-8">
        <h2 className="text-2xl font-bold mb-4">🗺️ Spatial Visualization</h2>

        {heatmapUrl ? (
          <div
            className="bg-gray-100 rounded-lg overflow-hidden"
            style={{ height: "500px" }}
          >
            <MapContainer
              bounds={leafletBounds}
              zoom={4}
              style={{ height: "100%" }}
            >
              <TileLayer
                url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                attribution="&copy; OpenStreetMap contributors"
              />
              <ImageOverlay url={heatmapUrl} bounds={leafletBounds} />
            </MapContainer>
          </div>
        ) : (
          <div className="bg-gray-100 rounded-lg h-96 flex items-center justify-center text-gray-500">
            Loading map...
          </div>
        )}
      </div>

      {/* Layer Statistics */}
      {layerData && (
        <div className="bg-white rounded-lg shadow-lg p-6">
          <h2 className="text-2xl font-bold mb-4">📊 Layer Statistics</h2>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div className="bg-blue-50 p-4 rounded">
              <p className="text-sm text-gray-600">Min Value</p>
              <p className="text-2xl font-bold">
                {layerData.statistics.min?.toFixed(2)}
              </p>
            </div>
            <div className="bg-blue-50 p-4 rounded">
              <p className="text-sm text-gray-600">Max Value</p>
              <p className="text-2xl font-bold">
                {layerData.statistics.max?.toFixed(2)}
              </p>
            </div>
            <div className="bg-blue-50 p-4 rounded">
              <p className="text-sm text-gray-600">Mean Value</p>
              <p className="text-2xl font-bold">
                {layerData.statistics.mean?.toFixed(2)}
              </p>
            </div>
            <div className="bg-blue-50 p-4 rounded">
              <p className="text-sm text-gray-600">Data Points</p>
              <p className="text-2xl font-bold">{layerData.statistics.count}</p>
            </div>
          </div>

          {layerData.nodata_count > 0 && (
            <p className="mt-4 text-sm text-gray-600">
              Missing values: {layerData.nodata_count} pixels
            </p>
          )}
        </div>
      )}
    </div>
  );
}

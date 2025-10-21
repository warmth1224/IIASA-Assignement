import axiosInstance from './client';
import { RasterUpload } from '../store/dataStore';

export const rasterApi = {
    uploadFile: async (fileUrl: string): Promise<RasterUpload> => {
        const response = await axiosInstance.post('/raster/upload', null, {
            params: { file_url: fileUrl },
        });
        return response.data;
    },

    listUploads: async (skip: number = 0, limit: number = 10): Promise<RasterUpload[]> => {
        const response = await axiosInstance.get('/raster/uploads', {
            params: { skip, limit },
        });
        return response.data;
    },

    getMetadata: async (uploadId: number) => {
        const response = await axiosInstance.get(`/raster/uploads/${uploadId}/metadata`);
        return response.data;
    },

    getLayerData: async (
        uploadId: number,
        layerName: string,
        timeIndex: number = 0
    ) => {
        const response = await axiosInstance.get(
            `/raster/uploads/${uploadId}/layer/${layerName}`,
            {
                params: { time_index: timeIndex },
            }
        );
        return response.data;
    },

    compareLayers: async (
        uploadId: number,
        layer1: string,
        layer2: string,
        timeIndex1: number = 0,
        timeIndex2: number = 1
    ) => {
        const response = await axiosInstance.get(`/raster/uploads/${uploadId}/compare`, {
            params: {
                layer1,
                layer2,
                time_index1: timeIndex1,
                time_index2: timeIndex2,
            },
        });
        return response.data;
    },

    getTimeSeries: async (
        uploadId: number,
        layer: string,
        lat: number,
        lon: number
    ) => {
        const response = await axiosInstance.get(
            `/raster/uploads/${uploadId}/timeseries`,
            {
                params: { layer, lat, lon },
            }
        );
        return response.data;
    },
};
import axiosInstance from './client';
import { DataUpload } from '../store/dataStore';

export const dataApi = {
    uploadFile: async (file: File): Promise<DataUpload> => {
        const formData = new FormData();
        formData.append('file', file);

        const response = await axiosInstance.post('/data/upload', formData, {
            headers: {
                'Content-Type': 'multipart/form-data',
            },
        });
        return response.data;
    },

    listUploads: async (skip: number = 0, limit: number = 10): Promise<DataUpload[]> => {
        const response = await axiosInstance.get('/data/uploads', {
            params: { skip, limit },
        });
        return response.data;
    },

    getPreview: async (uploadId: number, limit: number = 100) => {
        const response = await axiosInstance.get(`/data/uploads/${uploadId}/preview`, {
            params: { limit },
        });
        return response.data;
    },

    getStatistics: async (uploadId: number) => {
        const response = await axiosInstance.get(`/data/uploads/${uploadId}/statistics`);
        return response.data;
    },
};
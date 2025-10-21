import { create } from 'zustand';

export interface DataUpload {
    id: number;
    filename: string;
    file_size: number;
    row_count: number;
    columns: string[];
    data_summary: any;
    uploaded_at: string;
}

export interface RasterUpload {
    id: number;
    filename: string;
    file_size: number;
    bounds: any;
    layers: any[];
    uploaded_at: string;
}

interface DataStore {
    dataUploads: DataUpload[];
    rasterUploads: RasterUpload[];
    selectedDataUpload: DataUpload | null;
    selectedRasterUpload: RasterUpload | null;

    setDataUploads: (uploads: DataUpload[]) => void;
    setRasterUploads: (uploads: RasterUpload[]) => void;
    addDataUpload: (upload: DataUpload) => void;
    addRasterUpload: (upload: RasterUpload) => void;
    selectDataUpload: (upload: DataUpload | null) => void;
    selectRasterUpload: (upload: RasterUpload | null) => void;
    clearAll: () => void;
}

export const useDataStore = create<DataStore>((set) => ({
    dataUploads: [],
    rasterUploads: [],
    selectedDataUpload: null,
    selectedRasterUpload: null,

    setDataUploads: (uploads) => set({ dataUploads: uploads }),
    setRasterUploads: (uploads) => set({ rasterUploads: uploads }),

    addDataUpload: (upload) =>
        set((state) => ({ dataUploads: [...state.dataUploads, upload] })),

    addRasterUpload: (upload) =>
        set((state) => ({ rasterUploads: [...state.rasterUploads, upload] })),

    selectDataUpload: (upload) => set({ selectedDataUpload: upload }),
    selectRasterUpload: (upload) => set({ selectedRasterUpload: upload }),

    clearAll: () => set({
        dataUploads: [],
        rasterUploads: [],
        selectedDataUpload: null,
        selectedRasterUpload: null,
    }),
}));
import { create } from 'zustand';

export interface FileItem {
    uid: string;
    name: string;
    status: 'pending' | 'processing' | 'done' | 'error';
    progress: number;
    sourceType: string;
    error?: string;
}

interface IngestionState {
    files: FileItem[];
    globalProgress: number;
}

interface IngestionActions {
    addFile: (file: FileItem) => void;
    updateFile: (uid: string, updates: Partial<FileItem>) => void;
    setFiles: (files: FileItem[]) => void;
    setGlobalProgress: (progress: number) => void;
    clearFiles: () => void;
}

const useIngestionStore = create<IngestionState & IngestionActions>((set) => ({
    files: [],
    globalProgress: 0,

    addFile: (file) => set((state) => ({
        files: [...state.files, file],
        globalProgress: calculateGlobalProgress([...state.files, file])
    })),

    updateFile: (uid, updates) => set((state) => ({
        files: state.files.map(f => f.uid === uid ? { ...f, ...updates } : f),
        globalProgress: calculateGlobalProgress(state.files)
    })),

    setFiles: (files) => set({ files, globalProgress: calculateGlobalProgress(files) }),

    setGlobalProgress: (progress) => set({ globalProgress: progress }),

    clearFiles: () => set({ files: [], globalProgress: 0 })
}));

// Helper function to calculate global progress based on file statuses
function calculateGlobalProgress(files: FileItem[]): number {
    if (files.length === 0) return 0;
    
    const totalFiles = files.length;
    const doneFiles = files.filter(f => f.status === 'done').length;
    const processingFiles = files.filter(f => f.status === 'processing').length;
    const errorFiles = files.filter(f => f.status === 'error').length;

    // Weight: Done = 100%, Processing = 50%, Error = 0%, Pending = 0%
    const weightedSum = (doneFiles * 1.0) + (processingFiles * 0.5);
    
    return Math.floor((weightedSum / totalFiles) * 100);
}

export default useIngestionStore;

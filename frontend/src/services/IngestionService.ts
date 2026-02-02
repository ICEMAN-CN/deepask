// Mock Service - In a real app, this would call /api/v1/ingest/file
export class IngestionService {
    
    static async uploadFile(file: File, tenantId: string, sourceType: string): Promise<{ success: boolean; jobId: string; message?: string }> {
        // Mock delay
        await new Promise(resolve => setTimeout(resolve, 500));

        if (file.size > 50 * 1024 * 1024) {
            return { success: false, message: "File size exceeds 50MB limit" };
        }

        return { success: true, jobId: `job_${Date.now()}_${Math.floor(Math.random() * 10000)}` };
    }

    static async getStatus(jobId: string): Promise<{ jobId: string; status: 'pending' | 'processing' | 'done' | 'error'; progress: number; error?: string }> {
        // Mock status progression
        await new Promise(resolve => setTimeout(resolve, 200));

        if (Math.random() > 0.5) {
            const hash = parseInt(jobId.split('_')[1]);
            const progress = Math.min(hash % 100, 100);

            if (progress < 100) {
                return { jobId, status: 'processing', progress };
            } else {
                return { jobId, status: 'done', progress: 100 };
            }
        }

        return { jobId, status: 'error', progress: 0, error: "Job not found" };
    }

    static async deleteFile(fileId: string): Promise<{ success: boolean }> {
        await new Promise(resolve => setTimeout(resolve, 300));
        return { success: true };
    }
}

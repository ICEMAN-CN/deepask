import React, { useState, useEffect } from 'react';
import { Upload, message, Button, Table, Progress, Card, Form, Input, Select, Tag, Popconfirm, Space, Typography, Divider, UploadOutlined, InboxOutlined, DeleteOutlined, PlusOutlined, SettingOutlined } from '@ant-design/icons';
import { InboxOutlined } from '@ant-design/icons';
import { UploadOutlined } from '@ant-design/icons';
import { createStyles } from 'antd-stylein-components';
import type { UploadChangeParam, UploadFile } from 'antd/es/upload';

// Mock Service - In a real app, this would call fetch("/api/v1/ingest/status")
const mockIngestService = {
    getStatus: async (jobId: string) => {
        return new Promise(resolve => {
            setTimeout(() => resolve({
                jobId,
                status: 'processing',
                progress: 45,
                currentFile: 'example.pdf'
            }), 500);
        });
    },
    startIngestion: async (file: File, tenantId: string, sourceType: string) => {
        return new Promise(resolve => {
            setTimeout(() => resolve({ success: true, jobId: 'job_' + Date.now() }), 1000);
        });
    },
    deleteFile: async (fileId: string) => {
        return new Promise(resolve => setTimeout(() => resolve({ success: true }), 500));
    }
};

interface IngestionFile {
    uid: string;
    name: string;
    status: 'pending' | 'processing' | 'done' | 'error';
    progress: number;
    sourceType: string;
    error?: string;
}

const DataIngestionPage: React.FC = () => {
    const [fileList, setFileList] = useState<IngestionFile[]>([]);
    const [uploading, setUploading] = useState(false);
    const [globalProgress, setGlobalProgress] = useState(0);
    const [selectedFileType, setSelectedFileType] = useState<string>('pdf');

    const handleUpload = async (info: any, file: any) => {
        const newFile: IngestionFile = {
            uid: `${Date.now()}-${Math.random()}`,
            name: file.name,
            status: 'pending',
            progress: 0,
            sourceType: selectedFileType
        };

        setFileList([newFile, ...fileList]);
        setUploading(true);

        try {
            const result = await mockIngestService.startIngestion(file, 'default_tenant', selectedFileType);

            if (result.success) {
                newFile.status = 'processing';
                newFile.uid = result.jobId;
                setFileList(prev => prev.map(f => f.uid === newFile.uid ? newFile : f));
                pollJobStatus(result.jobId);
            } else {
                newFile.status = 'error';
                setFileList(prev => prev.map(f => f.uid === newFile.uid ? newFile : f));
            }
        } catch (error) {
            console.error('Upload failed:', error);
            newFile.status = 'error';
            newFile.error = 'Upload failed';
            setFileList(prev => prev.map(f => f.uid === newFile.uid ? newFile : f));
        } finally {
            setUploading(false);
        }
    };

    const pollJobStatus = async (jobId: string) => {
        const interval = setInterval(async () => {
            const status = await mockIngestService.getStatus(jobId);
            
            setFileList(prev => prev.map(f => f.uid === jobId ? { ...f, ...status } : f));
            
            const allDone = prev.every(f => f.status !== 'processing');
            const currentProgress = prev.reduce((sum, f) => sum + (f.status === 'done' ? f.progress : 0), 0);
            
            setGlobalProgress(Math.floor(currentProgress / prev.length));

            if (allDone) {
                clearInterval(interval);
                message.success('All files processed successfully!');
            }
        }, 2000);
    };

    const handleDelete = (fileId: string) => {
        // mockIngestService.deleteFile(fileId); // Would call backend in real app
        setFileList(prev => prev.filter(f => f.uid !== fileId));
    };

    const fileTableColumns = [
        {
            title: 'File Name',
            dataIndex: 'name',
            key: 'name',
        },
        {
            title: 'Type',
            dataIndex: 'sourceType',
            key: 'sourceType',
            render: (type: string) => (
                <Tag color={type === 'pdf' ? 'red' : type === 'docx' ? 'blue' : 'green'}>
                    {type.toUpperCase()}
                </Tag>
            ),
        },
        {
            title: 'Status',
            dataIndex: 'status',
            key: 'status',
            render: (status: string) => {
                let color = 'default';
                if (status === 'processing') color = 'processing';
                if (status === 'done') color = 'success';
                if (status === 'error') color = 'error';
                return <Tag color={color}>{status.toUpperCase()}</Tag>;
            },
        },
        {
            title: 'Progress',
            dataIndex: 'progress',
            key: 'progress',
            render: (progress: number) => <Progress percent={progress} size="small" status={progress === 100 ? 'success' : 'active'} />,
        },
        {
            title: 'Action',
            key: 'action',
            render: (_, record: IngestionFile) => (
                <Button
                    type="text"
                    danger
                    size="small"
                    icon={<DeleteOutlined />}
                    onClick={() => handleDelete(record.uid)}
                >
                    Delete
                </Button>
            ),
        },
    ];

    return (
        <div style={{ padding: '24px', minHeight: '100vh', background: '#f5f5f5' }}>
            <Card title="Data Ingestion" bordered={false} style={{ marginBottom: 24 }}>
                <div style={{ display: 'flex', gap: 16, alignItems: 'center', marginBottom: 16 }}>
                    <Upload.Dragger
                        name="file"
                        multiple
                        accept=".pdf,.docx,.txt"
                        showUploadList={false}
                        customRequest={({ onError }) => {
                            message.error(`${info.file.name} file upload failed.`);
                        }}
                    >
                        <Button icon={<UploadOutlined />}>Click or Drag to Upload</Button>
                    </Upload.Dragger>
                    
                    <Space />
                    
                    <Select
                        defaultValue="pdf"
                        style={{ width: 120 }}
                        onChange={(value) => setSelectedFileType(value as string)}
                        options={[
                            { value: 'pdf', label: 'PDF (.pdf)' },
                            { value: 'docx', label: 'Word (.docx)' },
                            { value: 'txt', label: 'Text (.txt)' },
                            { value: 'csv', label: 'CSV (.csv)' }
                        ]}
                    />
                    
                    <Progress type="circle" percent={globalProgress} status={globalProgress === 100 ? 'success' : 'active'} showInfo={false} />
                </div>

                <Divider orientation="left">Uploaded Files</Divider>

                <Table
                    columns={fileTableColumns}
                    dataSource={fileList}
                    rowKey="uid"
                    pagination={false}
                    style={{ marginTop: 16 }}
                    loading={uploading}
                />
            </Card>
        </div>
    );
};

export default DataIngestionPage;

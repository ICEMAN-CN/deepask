import React from 'react';
import { Card, Button, Upload, Table, Tag, message } from 'antd';
import { InboxOutlined, UploadOutlined } from '@ant-design/icons';

function DataIngestionPage() {
  return (
    <div className="p-8">
      <Card title="Data Ingestion" className="max-w-4xl mx-auto">
        <div className="space-y-4">
          <Upload.Dragger
            name="file"
            multiple
            action="/api/v1/ingest/file"
            accept=".pdf,.docx,.txt,.csv"
            icon={<UploadOutlined />}
          >
            <p className="ant-upload-drag-icon">
              Click or drag file to this area to upload
            </p>
          </Upload.Dragger>

          <Card title="Source Configuration" className="mt-4">
            <Table
              dataSource={[
                { key: '1', type: 'Local File', status: 'Active' },
                { key: '2', type: 'API Database', status: 'Configurable' },
              ]}
              pagination={false}
              size="small"
            />
          </Card>

          <Button type="primary" icon={<InboxOutlined />} block>
            View Ingestion Queue
          </Button>
        </div>
      </Card>
    </div>
  );
}

export default DataIngestionPage;

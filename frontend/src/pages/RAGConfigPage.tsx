import React, { useState, useEffect } from 'react';
import { Form, Input, Select, Button, Space, Card, Divider, Typography, message, Tag, Switch, Slider, Tooltip } from 'antd';
import { SettingOutlined, PlusOutlined, ApiOutlined, KeyOutlined, DatabaseOutlined } from '@ant-design/icons';
import { createStyles } from 'antd-stylein-components';

const { Title, Text } = Typography;

// Mock Config Service - In a real app, this would call /api/v1/config
const mockConfigService = {
    fetchConfig: async (tenantId: string) => {
        return new Promise(resolve => {
            setTimeout(() => resolve({
                tenantId: tenantId,
                providers: {
                    embedding: { provider: 'local', baseUrl: 'http://localhost:11434/api/embed', modelName: 'bge-m3' },
                    llm: { provider: 'local', baseUrl: "http://localhost:11434/v1", modelName: 'qwen2.5:7b' }
                },
                ragStrategy: {
                    enableHybridSearch: true,
                    enableReranking: false,
                    topK: 5,
                    chunkSize: 500
                }
            }), 500);
        });
    },
    updateConfig: async (tenantId: string, config: any) => {
        return new Promise(resolve => {
            setTimeout(() => resolve({ success: true }), 1000);
            message.success('Configuration updated successfully!');
        });
    },
    testConnection: async (type: 'embedding' | 'llm', url: string) => {
        return new Promise(resolve => {
            setTimeout(() => {
                if (Math.random() > 0.3) {
                    message.success('Connection successful!');
                } else {
                    message.error('Connection failed. Please check URL and API Key.');
                }
                resolve({ status: Math.random() > 0.5 ? 'success' : 'failed' });
            }, 1500);
        });
    }
};

const RAGConfigPage: React.FC = () => {
    const [form] = useState<any>({
        tenantId: 'default_tenant',
        // Embedding Config
        embeddingProvider: 'local',
        embeddingBaseUrl: 'http://localhost:11434/api/embed',
        embeddingModelName: 'bge-m3',
        // LLM Config
        llmProvider: 'local',
        llmBaseUrl: "http://localhost:11434/v1",
        llmModelName: 'qwen2.5:7b',
        // RAG Strategy
        enableHybridSearch: true,
        enableReranking: false,
        topK: 5,
        chunkSize: 500
    });

    const [loading, setLoading] = useState(false);
    const [config, setConfig] = useState<any>(null);

    // Initial Load
    useEffect(() => {
        loadConfig();
    }, []);

    const loadConfig = async () => {
        setLoading(true);
        const data = await mockConfigService.fetchConfig(form.tenantId);
        setConfig(data);
        setLoading(false);
    };

    const handleProviderChange = (field: string, value: string) => {
        setForm(prev => ({ ...prev, [field]: value }));
    };

    const handleTestConnection = async (type: 'embedding' | 'llm') => {
        setLoading(true);
        const url = type === 'embedding' ? form.embeddingBaseUrl : form.llmBaseUrl;
        const result = await mockConfigService.testConnection(type, url);
        setLoading(false);
        if (result.status === 'success') {
            message.success(`${type.toUpperCase()} connection test passed!`);
        } else {
            message.error(`${type.toUpperCase()} connection test failed.`);
        }
    };

    const handleSubmit = async () => {
        setLoading(true);
        const result = await mockConfigService.updateConfig(form.tenantId, {
            providers: {
                embedding: {
                    provider: form.embeddingProvider,
                    baseUrl: form.embeddingBaseUrl,
                    modelName: form.embeddingModelName
                },
                llm: {
                    provider: form.llmProvider,
                    baseUrl: form.llmBaseUrl,
                    modelName: form.llmModelName
                }
            },
            ragStrategy: {
                enableHybridSearch: form.enableHybridSearch,
                enableReranking: form.enableReranking,
                topK: form.topK,
                chunkSize: form.chunkSize
            }
        });
        setLoading(false);
    };

    return (
        <div style={{ padding: '24px', minHeight: '100vh', background: '#f0f2f5' }}>
            <Card title="RAG Configuration" bordered={false} style={{ maxWidth: 1200, margin: '0 auto' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 24 }}>
                    <Title level={3}>System Settings</Title>
                    <Button type="primary" icon={<SettingOutlined />} onClick={loadConfig} loading={loading}>Reload</Button>
                </div>

                <Form layout="vertical" onFinish={handleSubmit} initialValues={form} onValuesChange={setForm}>

                    {/* Section 1: Data Sources */}
                    <Divider orientation="left">Data Sources</Divider>
                    <div style={{ background: '#fff', padding: '24px', borderRadius: '8px', border: '1px solid #f0f0f0' }}>
                        <Form.Item label="Active Data Sources">
                            <div style={{ display: 'flex', gap: '10px' }}>
                                <Tag color="blue" icon={<DatabaseOutlined />}>Local File Upload</Tag>
                                <Tag color="green" icon={<ApiOutlined />}>API Integration (Coming Soon)</Tag>
                                <Tag color="orange" icon={<ApiOutlined />}>Crawler (Coming Soon)</Tag>
                            </div>
                        </Form.Item>
                        <Button icon={<PlusOutlined />} block style={{ marginTop: 8 }}>Add New Source</Button>
                    </div>

                    {/* Section 2: Embedding Configuration */}
                    <Divider orientation="left">Embedding Configuration</Divider>
                    <div style={{ background: '#fff', padding: '24px', borderRadius: '8px', border: '1px solid #f0f0f0' }}>
                        <Space direction="vertical" size="large">
                            <Form.Item label="Provider">
                                <Select
                                    value={form.embeddingProvider}
                                    onChange={(val) => handleProviderChange('embeddingProvider', val)}
                                    options={[
                                        { value: 'local', label: 'Local (Ollama)' },
                                        { value: 'openai', label: 'OpenAI (Cloud)' },
                                        { value: 'azure', label: 'Azure OpenAI' }
                                    ]}
                                    style={{ width: '100%' }}
                                />
                            </Form.Item>
                            <Form.Item label="Base URL">
                                <Input
                                    placeholder="http://localhost:11434/api/embed"
                                    prefix={<ApiOutlined />}
                                    value={form.embeddingBaseUrl}
                                    onChange={(e) => handleProviderChange('embeddingBaseUrl', e.target.value)}
                                    addon={
                                        <Button size="small" onClick={() => handleTestConnection('embedding')}>Test</Button>
                                    }
                                    style={{ width: '100%' }}
                                />
                            </Form.Item>
                            <Form.Item label="Model Name">
                                <Input
                                    placeholder="bge-m3"
                                    value={form.embeddingModelName}
                                    onChange={(e) => handleProviderChange('embeddingModelName', e.target.value)}
                                    suffix={<Tooltip title="Embedding Dimension: 768">
                                        <Tag color="blue">768</Tag>
                                    </Tooltip>}
                                    style={{ width: '100%' }}
                                />
                            </Form.Item>
                        </Space>
                    </div>

                    {/* Section 3: LLM Configuration */}
                    <Divider orientation="left">LLM Configuration</Divider>
                    <div style={{ background: '#fff', padding: '24px', borderRadius: '8px', border: '1px solid #f0f0f0' }}>
                        <Space direction="vertical" size="large">
                            <Form.Item label="Provider">
                                <Select
                                    value={form.llmProvider}
                                    onChange={(val) => handleProviderChange('llmProvider', val)}
                                    options={[
                                        { value: 'local', label: 'Local (Ollama)' },
                                        { value: 'openai', label: 'OpenAI (Cloud)' }
                                    ]}
                                    style={{ width: '100%' }}
                                />
                            </Form.Item>
                            <Form.Item label="Base URL">
                                <Input
                                    placeholder="http://localhost:11434/v1"
                                    value={form.llmBaseUrl}
                                    onChange={(e) => handleProviderChange('llmBaseUrl', e.target.value)}
                                    addon={
                                        <Button size="small" onClick={() => handleTestConnection('llm')}>Test</Button>
                                    }
                                    style={{ width: '100%' }}
                                />
                            </Form.Item>
                            <Form.Item label="Model Name">
                                <Input
                                    placeholder="qwen2.5:7b"
                                    value={form.llmModelName}
                                    onChange={(e) => handleProviderChange('llmModelName', e.target.value)}
                                    style={{ width: '100%' }}
                                />
                            </Form.Item>
                        </Space>
                    </div>

                    {/* Section 4: RAG Strategy */}
                    <Divider orientation="left">RAG Strategy</Divider>
                    <div style={{ background: '#fff', padding: '24px', borderRadius: '8px', border: '1px solid #f0f0f0' }}>
                        <Space direction="vertical" size="large">
                            <Form.Item label="Hybrid Search (Vector + Keyword)">
                                <Switch
                                    checked={form.enableHybridSearch}
                                    onChange={(checked) => handleProviderChange('enableHybridSearch', checked)}
                                    checkedChildren="Enable Reranking"
                                />
                            </Form.Item>
                            <Form.Item label="Top-K Retrieval">
                                <Slider
                                    min={3}
                                    max={20}
                                    value={form.topK}
                                    onChange={(val) => handleProviderChange('topK', val)}
                                    marks={{
                                        3: '3',
                                        5: '5',
                                        10: '10',
                                        20: '20'
                                    }}
                                />
                                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '12px' }}>
                                    <span>Conservative</span>
                                    <span>Aggressive</span>
                                </div>
                            </Form.Item>
                            <Form.Item label="Chunk Size (Characters)">
                                <Input
                                    type="number"
                                    value={form.chunkSize}
                                    onChange={(e) => handleProviderChange('chunkSize', e.target.value)}
                                    style={{ width: 200 }}
                                />
                                <Text type="secondary" style={{ fontSize: 12 }}>Standard: 500 chars</Text>
                            </Form.Item>
                        </Space>
                    </div>

                    {/* Footer */}
                    <div style={{ marginTop: 24, textAlign: 'right' }}>
                        <Space>
                            <Button>Reset to Defaults</Button>
                            <Button type="primary" htmlType="submit" loading={loading}>Save Configuration</Button>
                        </Space>
                    </div>

                </Form>
            </Card>
        </div>
    );
};

export default RAGConfigPage;

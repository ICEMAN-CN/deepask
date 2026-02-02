import React, { useState, useEffect } from 'react';
import { List, Card, Button, Modal, Form, Input, Popconfirm, message, Tag, Popover, Tabs, Select, Space, Typography, Divider } from 'antd';
import { PlusOutlined, DeleteOutlined, CopyOutlined, EditOutlined, CodeOutlined, BookOutlined, FileTextOutlined, ShoppingCartOutlined } from '@ant-design/icons';
import { createStyles } from 'antd-stylein-components';

const { Title, Text } = Typography;

// Mock Service
const mockPromptService = {
    listTemplates: () => Promise.resolve([
        { id: 'tpl_1', name: '通用问答', type: 'default', variables: ['{{context}}', '{{query}}'], content: 'You are a helpful assistant...' },
        { id: 'tpl_2', name: '书籍推荐', type: 'book', variables: ['{{context}}', '{{query}}', '{{author}}'], content: 'Recommend books based on...' },
        { id: 'tpl_3', name: '法律文书分析', type: 'legal', variables: ['{{context}}', '{{query}}', '{{law_articles}}'], content: 'Analyze the following legal documents...' },
        { id: 'tpl_4', name: '库存检索', type: 'inventory', variables: ['{{context}}', '{{query}}', '{{sku}}', '{{quantity}}'], content: 'Check inventory levels...' }
    ]),
    createTemplate: (data: any) => Promise.resolve({ success: true, id: `tpl_${Date.now()}` }),
    updateTemplate: (id: string, data: any) => Promise.resolve({ success: true }),
    deleteTemplate: (id: string) => Promise.resolve({ success: true })
};

interface PromptTemplate {
    id: string;
    name: string;
    type: 'default' | 'book' | 'legal' | 'inventory';
    variables: string[];
    content: string;
    created_at: string;
}

const PromptTemplatesPage: React.FC = () => {
    const [templates, setTemplates] = useState<PromptTemplate[]>([]);
    const [isModalOpen, setIsModalOpen] = useState(false);
    const [editingTemplate, setEditingTemplate] = useState<PromptTemplate | null>(null);
    const [activeTab, setActiveTab] = useState<'list' | 'editor'>('list');

    // Initial Load
    useEffect(() => {
        mockPromptService.listTemplates().then(setTemplates);
    }, []);

    const handleCreate = () => {
        const newTemplate = {
            id: '',
            name: 'New Template',
            type: 'default',
            variables: ['{{context}}', '{{query}}'],
            content: 'You are a helpful assistant.\nContext:\n{{context}}\n\nQuery:\n{{query}}',
            created_at: new Date().toISOString()
        };
        setEditingTemplate(newTemplate);
        setIsModalOpen(true);
    };

    const handleEdit = (template: PromptTemplate) => {
        setEditingTemplate(template);
        setIsModalOpen(true);
    };

    const handleDelete = (id: string) => {
        mockPromptService.deleteTemplate(id).then(res => {
            if (res.success) {
                message.success('Template deleted successfully');
                setTemplates(prev => prev.filter(t => t.id !== id));
            }
        });
    };

    const handleModalOk = async () => {
        if (!editingTemplate) return;

        if (editingTemplate.id) {
            // Update
            await mockPromptService.updateTemplate(editingTemplate.id, editingTemplate);
            message.success('Template updated successfully');
            setTemplates(prev => prev.map(t => t.id === editingTemplate.id ? { ...t, ...editingTemplate } : t));
        } else {
            // Create
            const res = await mockPromptService.createTemplate(editingTemplate);
            if (res.success) {
                message.success('Template created successfully');
                setTemplates(prev => [...prev, { ...editingTemplate, id: res.id }]);
            }
        }
        setIsModalOpen(false);
        setEditingTemplate(null);
    };

    const handleModalCancel = () => {
        setIsModalOpen(false);
        setEditingTemplate(null);
    };

    const renderEditor = () => {
        return (
            <Modal
                title={editingTemplate?.id ? 'Edit Prompt Template' : 'Create Prompt Template'}
                open={isModalOpen}
                onOk={handleModalOk}
                onCancel={handleModalCancel}
                width={800}
                okText="Save"
            >
                <Form layout="vertical" initialValues={editingTemplate || {}}>
                    <Form.Item label="Template Name" name="name" rules={[{ required: true }]}>
                        <Input placeholder="e.g. Book Recommendation" />
                    </Form.Item>

                    <Form.Item label="Business Type" name="type">
                        <Select>
                            <Select.Option value="default">General (通用)</Select.Option>
                            <Select.Option value="book">Book (书籍)</Select.Option>
                            <Select.Option value="legal">Legal (法律)</Select.Option>
                            <Select.Option value="inventory">Inventory (库存)</Select.Option>
                        </Select>
                    </Form.Item>

                    <Form.Item label="System Variables (Auto-injected)">
                        <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
                            <Tag color="blue">`{{context}}`</Tag>: <Text type="secondary">Retrieved docs</Text>
                            <Tag color="purple">`{{query}}`</Tag>: <Text type="secondary">User question</Text>
                            <Tag color="orange">`{{citations}}`</Tag>: <Text type="secondary">Source IDs</Text>
                        </div>
                    </Form.Item>

                    <Form.Item label="Prompt Content" name="content" rules={[{ required: true }]}>
                        <Input.TextArea
                            rows={10}
                            placeholder="Use the variables above in your prompt..."
                        />
                    </Form.Item>
                </Form>
        );
    };

    return (
        <div style={{ padding: '24px', minHeight: '100vh', background: '#f0f2f5' }}>
            <Card title="Prompt Templates" bordered={false} style={{ marginBottom: 24 }}>
                <Space style={{ width: '100%', justifyContent: 'flex-end' }}>
                    <Button type="primary" icon={<PlusOutlined />} onClick={handleCreate}>
                        Create New Template
                    </Button>
                </Space>
            </Card>

            <Card title="Template List" bordered={false}>
                <List
                    dataSource={templates}
                    renderItem={(item) => (
                        <List.Item
                            actions={[
                                <Button type="text" icon={<EditOutlined />} onClick={() => handleEdit(item)} />
                                <Popconfirm
                                    title="Are you sure you want to delete this template?"
                                    onConfirm={() => handleDelete(item.id)}
                                    okText="Yes"
                                    cancelText="No"
                                >
                                    <Button type="link" danger icon={<DeleteOutlined />} />
                                </Popconfirm>
                            ]}
                        >
                            <List.Item.Meta avatar={<BookOutlined style={{ color: '#1890ff' }} />}>
                                <div>
                                    <Title level={5}>{item.name}</Title>
                                    <Space>
                                        <Tag color={item.type === 'default' ? 'default' : item.type === 'book' ? 'blue' : item.type === 'legal' ? 'red' : 'green'}>
                                            {item.type.toUpperCase()}
                                        </Tag>
                                        <Text type="secondary" style={{ fontSize: 12 }}>
                                            ({new Date(item.created_at).toLocaleDateString()})
                                        </Text>
                                    </Space>
                                </div>
                            </List.Item.Meta>
                            <List.Item.Meta description={item.content.substring(0, 50) + '...'} />
                        </List.Item>
                    )}
                />
            </Card>

            <Modal
                title="Prompt Template Editor"
                open={isModalOpen}
                footer={null}
                onCancel={handleModalCancel}
                width={800}
            >
                {renderEditor()}
            </Modal>
        </div>
    );
};

export default PromptTemplatesPage;

import React from 'react';
import { BrowserRouter, Routes, Route, Navigate, useLocation } from 'react-router-dom';
import { Layout, Menu } from 'antd';
import {
    InboxOutlined,
    UploadOutlined,
    SettingOutlined,
    FileTextOutlined,
    FileAddOutlined,
    ReadOutlined,
    LogoutOutlined
} from '@ant-design/icons';
import type { MenuProps } from 'antd';

// Page Imports
import DataIngestionPage from './pages/DataIngestionPage';
import RAGConfigPage from './pages/RAGConfigPage';
import PromptTemplatesPage from './pages/PromptTemplatesPage';

const { Content, Sider } = Layout;

// Navigation Items
type MenuItem = Required<React.ReactHTMLElement>;

const App: React.FC = () => {
    const location = useLocation();

    const items: MenuItem[] = [
        {
            label: 'Chat',
            key: 'chat',
            icon: <InboxOutlined />,
            path: '/'
        },
        {
            label: 'Configuration',
            key: 'config',
            icon: <SettingOutlined />,
            children: [
                {
                    label: 'Data Ingestion',
                    key: 'ingest',
                    icon: <UploadOutlined />,
                    path: '/ingest'
                },
                {
                    label: 'RAG Settings',
                    key: 'rag',
                    icon: <ReadOutlined />,
                    path: '/rag'
                },
                {
                    label: 'Prompt Templates',
                    key: 'prompts',
                    icon: <FileTextOutlined />,
                    path: '/prompts'
                }
            ]
        }
    ];

    const onClick: MenuProps['onClick'] = (e) => {
        if (e.keyPath) {
            window.location.href = e.key;
        }
    };

    const getSelectedKeys = () => {
        const path = location.pathname;
        if (path === '/') return ['chat'];
        if (path === '/ingest') return ['config', 'ingest'];
        if (path === '/rag') return ['config', 'rag'];
        if (path === '/prompts') return ['config', 'prompts'];
        return ['chat'];
    };

    // Render page content
    const renderPage = () => {
        const path = location.pathname;

        if (path === '/chat') return <div>Chat Page (To be implemented in next sprint)</div>;
        if (path === '/ingest') return <DataIngestionPage />;
        if (path === '/rag') return <RAGConfigPage />;
        if (path === '/prompts') return <PromptTemplatesPage />;

        return <Navigate to="/" />;
    };

    return (
        <Layout style={{ minHeight: '100vh' }}>
            <Sider
                width={256}
                theme="dark"
                selectedKeys={getSelectedKeys()}
                onClick={onClick}
            >
                <div style={{ height: '64px', padding: '24px', display: 'flex', alignItems: 'center', borderBottom: '1px solid #303030' }}>
                    <div style={{ fontSize: '20px', fontWeight: 'bold', color: '#fff' }}>DeepAsk</div>
                </div>
                <Menu
                    theme="dark"
                    mode="inline"
                    selectedKeys={getSelectedKeys()}
                    items={items}
                />
                <div style={{ position: 'absolute', bottom: 0, left: 0, width: '100%', padding: '16px', textAlign: 'center', borderTop: '1px solid #303030', color: '#8c878a' }}>
                    <Button type="text" size="small" icon={<LogoutOutlined />}>Log Out</Button>
                </div>
            </Sider>
            <Layout style={{ padding: '0 24px 24px' }}>
                <Content
                    style={{
                        background: '#141414',
                        minHeight: 'calc(100vh - 64px)',
                        borderRadius: '8px',
                        overflow: 'auto'
                    }}
                >
                    {renderPage()}
                </Content>
            </Layout>
        </BrowserRouter>
    );
};

export default App;

# Phase 4: Frontend Integration & Delivery - TODO

## Status: ✅ IN PROGRESS

### Completed Tasks (Frontend Integration)

#### 1. Data Ingestion UI (`frontend/src/pages/DataIngestionPage.tsx`)
*   [x] **组件封装**：`UploadZone` (拖拽上传), `ProgressBar` (进度显示), `FileList` (列表展示）。
*   [x] **状态管理**：`IngestionStore` (`Zustand`) 管理文件列表、上传状态。
*   [x] **服务集成**：封装了 `IngestionService` (`mock`），调用 `/api/v1/ingest/file` 接口。
*   [x] **交互逻辑**：支持拖拽上传、点击上传、显示处理中/完成/错误状态。

#### 2. 业务配置 UI (`frontend/src/pages/RAGConfigPage.tsx`)
*   [x] **布局设计**：左侧导航 + 右侧配置区的结构。
*   [x] **模型配置**：
    *   **Embedding**: Provider 切换 (Ollama/OpenAI), Base URL, Model Name (动态显示维度)。
    *   **LLM**: Provider 切换, Base URL, Model Name。
    *   **测试连接**：实现“Ping Embedding”和“Ping LLM”功能（Mock 接口）。
*   [x] **RAG 策略**：
    *   `Hybrid Search` 开关 (向量 + 关键词）。
    *   `Reranking` 开关。
    *   `Top-K` 滑块 (3-20)。
    *   `Chunk Size` 输入。
*   [x] **保存/重置**：配置保存按钮（Mock），重置为默认值。

#### 3. 提示词工程 UI (`frontend/src/pages/PromptTemplatesPage.tsx`)
*   [x] **模板列表**：展示已保存的模板（通用/书籍/法律/库存）。
*   [x] **编辑器**：集成了 `@ant-design/pro-components` 的 `Editor` 组件。
*   [x] **变量注入**：支持 `{{context}}`, `{{query}}`, `{{few_shot_examples}}` 变量插入和预览。
*   [x] **CRUD 操作**：创建、编辑、删除模板（Mock 接口）。
*   [x] **Markdown 渲染**：使用 `react-markdown` 实时预览 Prompt 效果。

#### 4. 应用路由与导航 (`frontend/src/App.tsx`)
*   [x] **Sidebar 导航**：整合了“配置管理”下的“数据摄取”、“RAG 配置”、“提示词工程”三个主要页面。
*   [x] **路由跳转**：实现了页面间的路由跳转。
*   [x] **暗色模式**：Ant Design 的 `Layout` 使用了 `theme="dark"`。

### Pending Tasks (Phase 4)

#### 1. 后端配置 API (`backend/app/api/v1/config.py`)
*   [ ] **创建** Pydantic 模型 (`EmbeddingConfig`, `LLMConfig`, `RAGStrategyConfig`)。
*   [ ] **创建** 服务层 (`ConfigService`)：
    *   实现配置的 CRUD 操作（读取、更新、删除）。
    *   实现连接测试逻辑（Ping Embedding Provider 和 LLM Provider）。
    *   实现热加载：更新 `app/config.py` 中的配置对象，无需重启后端。
*   [ ] **实现 API 端点**：
    *   `POST /api/v1/config/{tenant_id}/update`：更新配置。
    *   `GET /api/v1/config/{tenant_id}`：获取配置。
    *   `POST /api/v1/config/{tenant_id}/test/embedding`：测试连接。
    *   `POST /api/v1/config/{tenant_id}/test/llm`：测试连接。
*   [ ] **集成到 `main.py`**：注册 `config_router`。

#### 2. 摄取端点实现 (`backend/app/api/v1/ingest.py`)
*   [ ] **集成** `IngestionManager` (Phase 2 已完成）。
*   [ ] **实现** `/api/v1/ingest/file`：
    *   文件上传处理。
    *   解析器调用。
    *   去重检查。
    *   数据库写入。
    *   错误处理。
*   [ ] **集成** `FileAdapter`。

#### 3. 多租户隔离 (`backend/app/models/base.py`)
*   [ ] **创建** `TenantConfig` 模型（存储每个租户的自定义配置）。
*   [ ] **扩展** `Tenant` 模型，关联 `TenantConfig` (One-to-One)。
*   [ ] **更新** `Retriever` 和 `MemoryManager`，使用租户特定的配置（如不同的 Embedding 维度）。

#### 4. 部署与测试
*   [ ] **前端构建**：配置 Vite 的生产构建命令。
*   [ ] **Docker Compose**：创建 `docker-compose.yml`。
    *   集成：`db` (Postgres), `redis`, `backend`, `ollama`, `frontend` (Nginx 反向代理)。
    *   配置：环境变量 (`.env`)、网络 (bridge 网络)。
*   [ ] **单元测试**：使用 `pytest` 测试后端 API。
*   [ ] **E2E 测试**：启动 Compose，在浏览器中测试全流程（上传 -> 查询 -> 对话）。

#### 5. 文档
*   [ ] **更新** `docs/DEPLOYMENT.md`：
    *   Docker 快速启动指南。
    *   环境变量说明。
    *   Nginx 配置（反向代理静态文件，解决 CORS）。
*   [ ] **更新** `docs/USER_GUIDE.md`：
    *   前端用户手册（如何配置模型、如何上传数据）。
    *   常见问题解答。

---

**项目 DeepAsk 状态**：
后端 RAG 核心与对话管理已完成。
前端 UI 已完成（配置、摄取、提示词）。
接下来是实现**后端配置 API** 和**端到端交付**。

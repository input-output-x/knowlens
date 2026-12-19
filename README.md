# KnowLens · 万物图解

让复杂的世界，一目了然。输入一个问题，生成一张可以查看来源、追问、编辑与收藏的知识图谱。

## Docker Compose 启动

在本目录执行以下命令，然后打开 http://localhost:8080 。默认使用 Mock，无需密钥。SQLite 保存在 Compose 的 graphs 数据卷中。

```sh
cp .env.example .env
docker compose up --build -d
docker compose logs -f
```

使用 `docker compose down` 停止服务。默认仅监听本机，面向本地单用户。

## 本地开发

需要 Python 3.11+、Node.js 22 和 npm。两个终端均从 knowlens 目录开始。

```sh
cd backend
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

```sh
cd frontend
npm ci
npm run dev
```

打开 http://localhost:5173 ，接口文档在 http://localhost:8000/docs 。本地 SQLite 默认位于 backend/knowlens.db。

## 配置模型和检索

| 环境变量 | 用途 |
|---|---|
| AI_MODE | mock（默认）或 live |
| AI_BASE_URL | OpenAI 兼容服务的 API 前缀，含 /v1 等服务商要求的路径 |
| AI_MODEL | 模型标识 |
| AI_API_KEY | 服务端密钥 |
| RETRIEVAL_URL | 可选，支持 JSON 输出的 SearXNG search 地址 |
| DATABASE_URL | 本地后端可覆盖 SQLite 文件位置，Compose 使用固定数据卷 |

Compose 从 .env 读取配置。本地开发可在启动后端前于 backend 目录执行 `set -a; . ../.env; set +a`。请按 shell 语法引用含特殊字符的值。密钥仅进入后端环境，.env、数据库与虚拟环境已加入忽略规则。

live 模式把问题发送至所配置的模型服务。启用检索后，后端先以 q 和 format=json 查询检索服务，再将标题、链接与摘要交给模型。没有检索结果时来源列表为空。服务异常、模型 JSON 不合法和无效引用会返回错误。

## 使用

点击推荐卡片，或输入问题并生成图谱。Mock 提供唐代三省六部、皇权与相权、美联储、Transformer、公司股权及知识论六套中文演示数据。其他问题在 Mock 下返回演示说明。Mock 追问使用预置解释。切换界面语言会更新导航和控件。

点击实体或连线打开详情。可编辑名称、拖动节点、展开或折叠分支，点击保存后保留修改与位置。星标加入收藏。知识库支持按问题、标题和分类搜索，分类可在列表内直接编辑。手机端通过顶部菜单进入历史，点击节点打开详情。

## API

| 方法 | 路径 | 请求 |
|---|---|---|
| POST | /api/v1/graphs/generate | question |
| POST | /api/v1/graphs/expand | graphId、targetId |
| POST | /api/v1/graphs/explain | graphId、targetId、可选 question |
| GET | /api/v1/graphs | 历史列表 |
| GET / DELETE | /api/v1/graphs/{id} | 读取或删除记录 |
| PUT | /api/v1/graphs/{id} | graph、favorite、category |
| GET | /api/v1/health | 服务状态和模式 |

## 验证

```sh
cd backend
.venv/bin/python -m pytest -q
cd ../frontend
npm run build
npx playwright install chromium
npm test
```

浏览器测试会启动独立前后端和临时 SQLite 数据库，使用端口 8179 和 5179。本机已有 Google Chrome 时也可执行 `CHROME_CHANNEL=chrome npm test`。

[实施计划、任务拆解与架构](docs/architecture.md)

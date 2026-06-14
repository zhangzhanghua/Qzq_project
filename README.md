# 晋北煤业机电设备检修监督(监管)平台

企业级煤矿机电设备检修监管平台，基于 Python FastAPI + PostgreSQL + Redis + Celery + APScheduler + Vue3 + Element Plus 技术栈开发。

## 项目特性

- **设备生命周期管理**：设备从创建到报废的全生命周期管理
- **检修模板管理**：支持自定义检修模板和检修项
- **自动任务生成**：根据检修周期自动生成维护任务
- **四级权限管理**：超级管理员、管理员、队长、维护人员
- **动态表单配置**：支持自定义检修表单字段
- **文件上传管理**：支持图片、视频、文档上传到FTP/SFTP
- **数据统计分析**：设备状态、检修完成率、故障排行等
- **实时通知提醒**：超期提醒、任务提醒等

## 技术栈

### 后端
- **Web框架**：FastAPI
- **数据库**：PostgreSQL
- **ORM**：SQLAlchemy
- **缓存**：Redis
- **任务队列**：Celery
- **定时任务**：APScheduler
- **认证**：JWT

### 前端
- **框架**：Vue 3
- **UI库**：Element Plus
- **状态管理**：Pinia
- **图表**：ECharts
- **构建工具**：Vite

## 项目结构

```
coal-maintenance-platform/
├── backend/                    # 后端项目
│   ├── app/
│   │   ├── api/               # API路由
│   │   ├── core/              # 核心配置
│   │   ├── models/            # 数据模型
│   │   ├── schemas/           # 数据验证
│   │   ├── services/          # 业务逻辑
│   │   ├── tasks/             # 定时任务
│   │   ├── utils/             # 工具函数
│   │   └── main.py            # 应用入口
│   ├── tests/                 # 单元测试
│   ├── requirements.txt       # Python依赖
│   └── Dockerfile             # Docker配置
├── frontend/                   # 前端项目
│   ├── src/
│   │   ├── api/               # API接口
│   │   ├── components/        # 公共组件
│   │   ├── layout/            # 布局组件
│   │   ├── router/            # 路由配置
│   │   ├── store/             # 状态管理
│   │   ├── utils/             # 工具函数
│   │   ├── views/             # 页面组件
│   │   └── main.ts            # 应用入口
│   ├── package.json           # Node依赖
│   └── Dockerfile             # Docker配置
├── nginx/                      # Nginx配置
├── docker-compose.yml          # Docker Compose配置
└── README.md                   # 项目说明
```

## 快速开始

### 环境要求

- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Redis 7+
- Docker & Docker Compose (推荐)

### 使用Docker Compose部署（推荐）

```bash
# 克隆项目
git clone <repository-url>
cd coal-maintenance-platform

# 启动所有服务
docker-compose up -d

# 查看日志
docker-compose logs -f

# 访问应用
# 前端：http://localhost
# 后端API：http://localhost:8000
# API文档：http://localhost:8000/docs
```

### 本地开发

#### 后端

```bash
# 进入后端目录
cd backend

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件配置数据库等信息

# 初始化数据库
python -c "from app.core import init_db; init_db()"

# 启动开发服务器
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### 前端

```bash
# 进入前端目录
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

### 运行测试

```bash
# 后端测试
cd backend
pytest

# 前端测试
cd frontend
npm run test
```

## 配置说明

### 环境变量

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| DATABASE_URL | 数据库连接URL | postgresql://user:password@localhost:5432/coal_maintenance |
| REDIS_URL | Redis连接URL | redis://localhost:6379/0 |
| JWT_SECRET_KEY | JWT密钥 | your-secret-key |
| FTP_HOST | FTP服务器地址 | localhost |
| FTP_PORT | FTP服务器端口 | 21 |
| FTP_USERNAME | FTP用户名 | |
| FTP_PASSWORD | FTP密码 | |
| CELERY_BROKER_URL | Celery消息代理URL | redis://localhost:6379/1 |

### 数据库配置

项目使用PostgreSQL数据库，默认配置：
- 数据库名：coal_maintenance
- 用户名：coal_user
- 密码：coal_password
- 端口：5432

## API接口

### 认证接口

- `POST /api/auth/login` - 用户登录
- `POST /api/auth/logout` - 用户登出
- `GET /api/auth/me` - 获取当前用户信息

### 设备管理

- `GET /api/devices` - 获取设备列表
- `POST /api/devices` - 创建设备
- `PUT /api/devices/{id}` - 更新设备
- `DELETE /api/devices/{id}` - 删除设备

### 检修模板

- `GET /api/maintenance-templates` - 获取模板列表
- `POST /api/maintenance-templates` - 创建模板
- `PUT /api/maintenance-templates/{id}` - 更新模板
- `DELETE /api/maintenance-templates/{id}` - 删除模板

### 检修任务

- `GET /api/maintenance-tasks` - 获取任务列表
- `PUT /api/maintenance-tasks/{id}/start` - 开始任务
- `PUT /api/maintenance-tasks/{id}/complete` - 完成任务

### 检修记录

- `GET /api/maintenance-records` - 获取记录列表
- `POST /api/maintenance-records` - 创建记录
- `POST /api/maintenance-records/{id}/upload-images` - 上传图片
- `POST /api/maintenance-records/{id}/upload-videos` - 上传视频

### 数据统计

- `GET /api/statistics/dashboard` - 获取看板数据
- `GET /api/statistics/device-status` - 获取设备状态统计

## 权限说明

| 角色 | 说明 | 权限 |
|------|------|------|
| 超级管理员 | 系统最高管理者 | 所有权限 |
| 管理员 | 矿长/科室主任 | 查看所有数据，不能修改 |
| 队长 | 队组负责人 | 管理本组设备和人员 |
| 维护人员 | 设备维护人员 | 执行维护任务，上传记录 |

## 部署说明

### 生产环境部署

1. **准备服务器**
   - Linux服务器（推荐CentOS 7+或Ubuntu 18.04+）
   - Docker 20.10+
   - Docker Compose 2.0+

2. **配置域名和SSL**
   - 配置域名解析
   - 申请SSL证书
   - 修改Nginx配置

3. **数据备份**
   - 配置PostgreSQL自动备份
   - 配置FTP文件备份

4. **监控告警**
   - 配置系统监控
   - 配置应用监控
   - 配置告警通知

### 性能优化

1. **数据库优化**
   - 添加索引
   - 配置连接池
   - 读写分离

2. **缓存优化**
   - Redis缓存热点数据
   - 静态资源缓存

3. **负载均衡**
   - 多实例部署
   - Nginx负载均衡

## 常见问题

### 1. 数据库连接失败

检查PostgreSQL服务是否启动，用户名密码是否正确。

### 2. FTP上传失败

检查FTP服务器配置，确保用户名密码正确，目录权限正确。

### 3. 定时任务不执行

检查APScheduler服务是否启动，检查任务配置是否正确。

## 开发规范

### 代码规范

- Python代码遵循PEP 8规范
- Vue代码遵循Vue 3风格指南
- 使用TypeScript进行类型检查

### Git规范

- 使用语义化版本号
- 提交信息使用中文
- 每个功能单独分支开发

### 测试规范

- 单元测试覆盖核心业务逻辑
- 接口测试覆盖所有API
- 集成测试覆盖关键流程

## 技术支持

如有问题，请联系开发团队。

## 许可证

本项目为企业内部项目，未经授权不得外传。

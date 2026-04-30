# 机房预约系统 (Classroom Reservation System)

学校机房预约管理系统，支持学生预约、教师审核、管理员管理。

## 功能特性

### 三种角色

| 角色 | 功能 |
|------|------|
| **学生** | 浏览机房、提交预约、取消预约、查看预约状态 |
| **教师** | 审核预约（通过/拒绝）、查看所有预约记录 |
| **管理员** | 管理账号（增删改查）、修改机房容量和说明、删除预约、清空预约 |

### 业务规则

- 预约日期范围：今天 ~ 未来 7 天，仅限周一至周五
- 每人同一时段只能预约一间机房
- 容量控制：每间机房每时段预约人数不超过容量上限
- 三间机房：机房A（20人）、机房B（50人）、机房C（100人）

## 技术栈

- **包管理**: uv
- **后端**: Python 3.11+ / FastAPI / SQLAlchemy / JWT 认证
- **数据库**: MySQL 8.0 (Docker)
- **前端**: Web SPA (HTML/CSS/JS) + PyQt5 桌面端
- **容器化**: Docker Compose

## 项目结构

```
ClassroomReservationSystem/
├── pyproject.toml              # uv 项目配置
├── requirements.txt            # pip 依赖清单
├── docker-compose.yml          # Docker 编排
├── Dockerfile                  # 后端镜像
├── .env.example                # 环境变量示例
├── mysql/init.sql              # 数据库初始化
├── scripts/init_db.py          # 种子数据脚本
└── src/
    ├── backend/                # FastAPI 后端
    │   ├── main.py             # 应用入口
    │   ├── config.py           # 配置
    │   ├── database.py         # 数据库连接
    │   ├── dependencies.py     # 认证/权限
    │   ├── exceptions.py       # 异常处理
    │   ├── models/             # 数据模型
    │   ├── schemas/            # Pydantic 校验
    │   ├── routers/            # API 路由
    │   └── services/           # 业务逻辑
    ├── frontend_web/           # Web 前端
    │   ├── index.html
    │   ├── css/style.css
    │   └── js/                 # SPA 模块
    └── frontend_desktop/       # PyQt5 桌面端
        ├── main.py             # 桌面入口
        ├── api_client.py       # API 客户端
        ├── styles.py           # 全局样式
        ├── workers.py          # 异步线程
        ├── windows/            # 各角色窗口
        └── widgets/            # 通用组件
```

## 快速开始

### 1. 环境准备

安装 [uv](https://docs.astral.sh/uv/) 包管理器和 [Docker](https://www.docker.com/)。

### 2. 启动数据库

```bash
docker-compose up -d mysql
```

等待 MySQL 健康检查通过（约 10-20 秒）。

### 3. 安装依赖

```bash
uv sync
```

### 4. 初始化数据库

```bash
uv run python -m scripts.init_db
```

这会创建表结构并写入种子数据（3 间机房 + 默认管理员 admin/admin123）。

### 5. 启动后端

```bash
uv run uvicorn src.backend.main:app --reload --host 0.0.0.0 --port 8000
```

访问 http://localhost:8000/ 进入 Web 前端。

### 6. 启动桌面端（可选）

```bash
uv sync --extra desktop
uv run python -m src.frontend_desktop.main
```

## 默认账号

| 角色 | 用户名 | 密码 |
|------|--------|------|
| 管理员 | admin | admin123 |

管理员登录后可创建学生和教师账号。

## API 接口

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| POST | `/api/auth/login` | 登录 | 公开 |
| GET | `/api/auth/me` | 当前用户信息 | 登录 |
| POST | `/api/users/` | 创建账号 | 管理员 |
| GET | `/api/users/` | 账号列表 | 管理员 |
| DELETE | `/api/users/{id}` | 删除账号 | 管理员 |
| GET | `/api/labs/` | 机房列表 | 登录 |
| PUT | `/api/labs/{id}` | 修改机房 | 管理员 |
| GET | `/api/labs/{id}/availability` | 机房可用性 | 登录 |
| POST | `/api/reservations/` | 创建预约 | 学生 |
| GET | `/api/reservations/` | 预约列表 | 登录 |
| PUT | `/api/reservations/{id}/cancel` | 取消预约 | 学生 |
| PUT | `/api/reservations/{id}/approve` | 通过预约 | 教师 |
| PUT | `/api/reservations/{id}/reject` | 拒绝预约 | 教师 |
| DELETE | `/api/reservations/{id}` | 删除预约 | 管理员 |
| DELETE | `/api/reservations/all` | 清空预约 | 管理员 |

## Docker 部署

```bash
docker-compose up -d
```

- Web 前端: http://localhost:8000/
- API 文档: http://localhost:8000/docs
- MySQL: localhost:3307

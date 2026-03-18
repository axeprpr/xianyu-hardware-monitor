# 闲鱼硬件价格实时监控

实时监控闲鱼上 CPU、主板、内存、硬盘、显卡、整机/笔记本的二手价格走势。

## 快速启动

```bash
# 1. 复制配置文件
cp .env.example .env

# 2. 编辑 .env，填入必要配置（OpenAI API Key 等）
vim .env

# 3. 启动所有服务
docker compose up -d

# 4. 访问
# 前端: http://localhost:3000
# API:  http://localhost:8000
# API 文档: http://localhost:8000/docs
```

## 技术栈

- **前端**: Next.js 14 + TailwindCSS + Recharts
- **后端**: FastAPI + SQLAlchemy + Alembic
- **数据库**: PostgreSQL + TimescaleDB
- **采集**: Playwright
- **AI分析**: OpenAI 兼容 API
- **缓存**: Redis
- **部署**: Docker Compose

## 功能

- 6 大品类监控: CPU / GPU / 主板 / 内存 / 硬盘 / 笔记本
- 价格走势图表（均价、中位数、区间）
- 降价排行榜
- 全文搜索
- 自动定时采集（每 4 小时）
- AI 智能匹配硬件型号

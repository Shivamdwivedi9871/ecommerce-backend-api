# Production Ready E-Commerce REST API with Caching, Background Workers, Docker, CI/CD, RAG, Agentic AI and MCP

# Tech Stack--->
    FastApi, Alembic, Pydantic, Celery, Redis, Postgresql, SqlAlchemy, Docker, Github Actions, Chromadb, Google gemini, MCP, Pytest


## Key Feature
1. Backend & Security --> 
    Used api/v1 for versioning
    JWT + Role based auth
    Password Reset
    Pagination
    Rate Limit
    Middleware
2. Performance & DevOps --->
    Redis Cache-Aside on products
    Celery async email worker
    Dockerfile + docker-compose.yaml
    GitHub Actions CI

3. AI & MCP Layer --->
     Chromadb + Gemini Rag for (/ai/sync, /ai/ask)
     Agentic AI tool calling (ai/agent)
     mcp_server.py

## Setup, .env & Commands
1. Local & Docker Run --->
    Take a Git clone
    in .env:
    DATABASE_URL=postgresql://POSTGRES_USER:POSTGRES_PASSWORD@localhost:5432/POSTGRES_DB
    SECRET_KEY=dummy_secret_key
    EMAIL= email
    POSTGRES_USER=db_user
    POSTGRES_PASSWORD=db_password
    POSTGRES_DB=db_name
    ALGORITHM=HS256
    ACCESS_TOKEN_TIME=30
    BROKER_URL=redis://localhost:6379/0
    BACKEND_URL=redis://localhost:6379/0
    GEMINI_API_KEY=your_gemini_key

    After run `docker compose up --build` to build the project and docker
    For Pytest use python -m pytest to test
    run locally use python -m uvicorn app.main:app --reload
    run Redis command --> `docker run -d --name <redis name> -p 6379:6379 redis:7-alpine`
    run celery Worker --> `celery -A app.core.workers.celery_app worker --loglevel=info --pool=solo`

2. MCP Server test:
    `python -c "from mcp_server import search_store_products;..."`
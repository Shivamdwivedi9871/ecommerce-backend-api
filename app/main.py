from fastapi.routing import APIRoute, APIRouter
from fastapi import FastAPI, Request
from slowapi import _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from fastapi.openapi.utils import get_openapi
from fastapi.middleware.cors import CORSMiddleware
from app.core.logger import logger
import time
from app.core.database import Base, engine
from app.auth.models import User
from app.auth.routers import router as auth_router
from app.products.models import Product
from app.products.routes import admin_router, public_router
from app.cart.routes import router as cart_router
from app.orders.routes import router as order_router
from app.core.limiter import limiter
from app.ai.routes import router as ai_router


Base.metadata.create_all(bind=engine)

app = FastAPI(title="My E-Commerce API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=['*'], allow_methods=['*'], allow_headers=['*'])
v1_router = APIRouter(prefix='/api/v1')
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
v1_router.include_router(auth_router)
v1_router.include_router(admin_router)
v1_router.include_router(public_router)
v1_router.include_router(cart_router)
v1_router.include_router(order_router)
v1_router.include_router(ai_router)
app.include_router(v1_router)

@app.middleware("http")
async def middleware_log_request(request:Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    calculate_duration = time.time() - start_time
    logger.info(f"ip: {request.client.host if request.client else "Unkown"}, method: {request.method}, URL_path: {request.url.path}, status_code: {response.status_code}, duration: {calculate_duration}")

    return response

@app.get("/health")
@limiter.limit("5/minute")
def health_check(request:Request):
    return {'status': 'ok'}

def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    
    openapi_schema=get_openapi(title=app.title, version=app.version, routes=app.routes)

    openapi_schema['components']['securitySchemes']={
        'BearerAuth':{
            'type': 'http',
            'scheme':'bearer',
            'bearerFormat': 'JWT'
        }
    }

    for path in openapi_schema['paths'].values():
        for method in path.values():
            method['security'] = [{'BearerAuth': []}]
    
    app.openapi_schema=openapi_schema

    return app.openapi_schema

app.openapi = custom_openapi
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.openapi.utils import get_openapi

from app.core.config import settings
from app.core.database import engine, Base
from app.api.routes import auth, users, protected


# Create the database tables
Base.metadata.create_all(bind=engine)


# Initialize the FastAPI application
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
)

# COnfigure CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust this in production for security
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(auth.router, prefix="/api/v1", tags=["Authentication"])
app.include_router(users.router, prefix="/api/v1", tags=["Users"])
app.include_router(protected.router, prefix="/api/v1", tags=["Protected"])

# Swagger UI customization
@app.get("/docs", include_in_schema=False)
async def custom_swagger_ui_html():
    return get_swagger_ui_html(
        openapi_url="/openapi.json",
        title=f"{settings.app_name} - Swagger UI",
        swagger_favicon_url="https://fastapi.tiangolo.com/img/favicon.png",
    )

@app.get("/openapi.json", include_in_schema=False)
async def get_open_api_endpoint():
    return get_openapi(
        title=settings.app_name,
        version=settings.app_version,
        routes=app.routes,
    )

@app.get("/health", tags=["Health Check"])
async def health_check():
    """
    Health check endpoint to verify that the application is running.
    """
    return {"status": "healthy", "app_name": settings.app_name, "version": settings.app_version}

@app.get("/")
async def root():
    return {
        "message": f"Welcome to {settings.app_name} API!",
        "version": settings.app_version,
        "docs": "/docs" if settings.debug else None,
        "redoc": "/redoc" if settings.debug else None,
        "status": "running",
    }
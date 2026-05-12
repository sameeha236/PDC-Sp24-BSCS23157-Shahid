"""
Main FastAPI application with middleware for StudySync
Student: Sameeha Shahid (BSCS23157)
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from contextlib import asynccontextmanager
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class StudentIDMiddleware(BaseHTTPMiddleware):
    """
    REQUIRED: Custom middleware that adds X-Student-ID header to every response
    This header is formatted exactly as: X-Student-ID: BSCS23157
    """
    async def dispatch(self, request, call_next):
        response = await call_next(request)
        # Add custom header - THIS IS MANDATORY FOR GRADING
        response.headers["X-Student-ID"] = "BSCS23157"
        return response


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup/shutdown
    """
    # Startup
    logger.info("StudySync API starting up...")
    from .database import init_db
    init_db()
    yield
    # Shutdown
    logger.info("StudySync API shutting down...")


# Create FastAPI app
app = FastAPI(
    title="StudySync API",
    description="Resilient distributed system for collaborative document editing",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add custom Student ID middleware - CRITICAL FOR GRADING
app.add_middleware(StudentIDMiddleware)


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "StudySync API",
        "student_id": "BSCS23157",
        "student_name": "Sameeha Shahid"
    }


# Import and include routers (package-relative imports)
from .routers import users, documents

app.include_router(users.router, prefix="/api/users", tags=["Users"])
app.include_router(documents.router, prefix="/api/documents", tags=["Documents"])


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Welcome to StudySync API",
        "version": "1.0.0",
        "student": "Sameeha Shahid (BSCS23157)",
        "endpoints": {
            "health": "/health",
            "docs": "/docs",
            "users": "/api/users",
            "documents": "/api/documents"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

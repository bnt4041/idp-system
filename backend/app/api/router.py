from fastapi import APIRouter
from app.api.health import router as health_router
from app.api.auth import router as auth_router
from app.api.documents import router as documents_router
from app.api.document_types import router as doc_types_router
from app.api.field_definitions import router as fields_router
from app.api.feedback import router as feedback_router
from app.api.export import router as export_router
from app.api.dashboard import router as dashboard_router

api_router = APIRouter()

api_router.include_router(health_router, tags=["Health"])
api_router.include_router(auth_router, prefix="/auth", tags=["Auth"])
api_router.include_router(dashboard_router, prefix="/dashboard", tags=["Dashboard"])
api_router.include_router(documents_router, prefix="/documents", tags=["Documents"])
api_router.include_router(doc_types_router, prefix="/document-types", tags=["Document Types"])
api_router.include_router(fields_router, prefix="/field-definitions", tags=["Field Definitions"])
api_router.include_router(feedback_router, prefix="/feedback", tags=["Feedback"])
api_router.include_router(export_router, prefix="/export", tags=["Export"])

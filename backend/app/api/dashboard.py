from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.services.document_service import DocumentService

router = APIRouter()


@router.get("")
def get_dashboard(db: Session = Depends(get_db), user: dict = Depends(get_current_user)):
    service = DocumentService(db)
    return service.get_dashboard_stats()

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.services.feedback_service import FeedbackService
from app.schemas.extraction_feedback import ExtractionFeedbackResponse, FeedbackListResponse

router = APIRouter()


@router.get("", response_model=FeedbackListResponse)
def list_feedback(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    service = FeedbackService(db)
    items, total = service.list_feedback(page=page, page_size=page_size)
    return FeedbackListResponse(
        items=[ExtractionFeedbackResponse.model_validate(fb) for fb in items],
        total=total,
    )


@router.get("/by-document/{document_id}", response_model=list[ExtractionFeedbackResponse])
def list_feedback_by_document(
    document_id: str,
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    service = FeedbackService(db)
    return service.list_feedback_by_document(document_id)


@router.get("/by-type/{document_type_id}", response_model=list[ExtractionFeedbackResponse])
def list_feedback_by_type(
    document_type_id: str,
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    service = FeedbackService(db)
    return service.list_feedback_by_type(document_type_id, limit=limit)

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.cd.eq_list_service import EqListService
from app.schemas.cd.eq_list_schema import EqListResponse

router = APIRouter(
    prefix="/cd/eq",
    tags=["Code - 설비코드관리"],
)


@router.get("", response_model=list[EqListResponse])
def get_eq_list(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return EqListService.get_eq_list(
        db=db,
        chnl_cd=current_user["chnlCd"],
    )
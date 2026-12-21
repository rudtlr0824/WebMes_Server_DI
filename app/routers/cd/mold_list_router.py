from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.cd.mold_list_service import MoldListService
from app.schemas.cd.mold_list_schema import MoldListResponse

router = APIRouter(
    prefix="/cd/mold",
    tags=["Code - 금형코드관리"],
)


@router.get("", response_model=MoldListResponse)
def get_mold_list(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return MoldListService.get_mold_list(
        db=db,
        chnl_cd=current_user["chnlCd"],
    )
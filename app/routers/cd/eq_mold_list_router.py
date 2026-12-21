from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.cd.eq_mold_list_service import EqMoldListService
from app.schemas.cd.eq_mold_list_schema import EqMoldListResponse

router = APIRouter(
    prefix="/cd/eq-mold",
    tags=["Code - 설비금형연계관리"],
)


@router.get("", response_model=EqMoldListResponse)
def get_eq_mold_list(
    eqNo: str = Query(...),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return EqMoldListService.get_eq_mold_list(
        db=db,
        chnl_cd=current_user["chnlCd"],
        eq_no=eqNo,
    )
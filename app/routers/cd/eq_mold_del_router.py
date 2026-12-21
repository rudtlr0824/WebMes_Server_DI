from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.cd.eq_mold_del_service import EqMoldDeleteService
from app.schemas.cd.eq_mold_del_schema import (
    EqMoldDeleteRequest,
    EqMoldDeleteResponse,
)

router = APIRouter(
    prefix="/cd/eq-mold",
    tags=["Code - 설비금형연계관리"],
)


@router.delete("", response_model=EqMoldDeleteResponse)
def delete_eq_mold(
    payload: EqMoldDeleteRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return EqMoldDeleteService.delete_eq_mold(
        db=db,
        chnl_cd=current_user["chnlCd"],
        payload=payload,
    )
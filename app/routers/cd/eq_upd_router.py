from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.cd.eq_upd_service import EqUpdateService
from app.schemas.cd.eq_upd_schema import (
    EqUpdateRequest,
    EqUpdateResponse,
)

router = APIRouter(
    prefix="/cd/eq",
    tags=["Code - 설비코드관리"],
)


@router.put("", response_model=EqUpdateResponse)
def update_eq(
    payload: EqUpdateRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return EqUpdateService.update_eq(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        payload=payload,
    )
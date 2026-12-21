from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.cd.mold_upd_service import MoldUpdateService
from app.schemas.cd.mold_upd_schema import (
    MoldUpdateRequest,
    MoldUpdateResponse,
)

router = APIRouter(
    prefix="/cd/mold",
    tags=["Code - 금형코드관리"],
)


@router.put("", response_model=MoldUpdateResponse)
def update_mold(
    payload: MoldUpdateRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return MoldUpdateService.update_mold(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        payload=payload,
    )
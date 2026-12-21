from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.schemas.cd.itm_upd_schema import (
    ItmUpdRequest,
    ItmUpdResponse,
)
from app.services.cd.itm_upd_service import ItmUpdService


router = APIRouter(
    prefix="/cd/item",
    tags=["Code - 품목마스터관리"],
)


@router.put("", response_model=ItmUpdResponse)
def update_item(
    payload: ItmUpdRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ItmUpdService.update_item(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        payload=payload,
    )
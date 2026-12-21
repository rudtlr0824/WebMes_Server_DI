from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.cd.itm_rep_upd_service import ItmRepUpdateService
from app.schemas.cd.itm_rep_upd_schema import (
    ItmRepUpdateRequest,
    ItmRepUpdateResponse,
)

router = APIRouter(
    prefix="/cd/item-rep",
    tags=["Code - 품목군관리"],
)


@router.put("", response_model=ItmRepUpdateResponse)
def update_item_rep(
    payload: ItmRepUpdateRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ItmRepUpdateService.update_item_rep(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        payload=payload,
    )
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.cd.itm_grp_upd_service import ItmGrpUpdateService
from app.schemas.cd.itm_grp_upd_schema import (
    ItmGrpUpdateRequest,
    ItmGrpUpdateResponse,
)

router = APIRouter(
    prefix="/cd/item-group",
    tags=["Code - 품목그룹관리"],
)


@router.put("", response_model=ItmGrpUpdateResponse)
def update_item_group(
    payload: ItmGrpUpdateRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ItmGrpUpdateService.update_item_group(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        payload=payload,
    )
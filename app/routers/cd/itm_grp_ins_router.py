from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.cd.itm_grp_ins_service import ItmGrpInsertService
from app.schemas.cd.itm_grp_ins_schema import (
    ItmGrpInsertRequest,
    ItmGrpInsertResponse,
)

router = APIRouter(
    prefix="/cd/item-group",
    tags=["Code - 품목그룹관리"],
)


@router.post("", response_model=ItmGrpInsertResponse)
def insert_item_group(
    payload: ItmGrpInsertRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ItmGrpInsertService.insert_item_group(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        payload=payload,
    )
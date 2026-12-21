from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.cd.itm_rep_ins_service import ItmRepInsertService
from app.schemas.cd.itm_rep_ins_schema import (
    ItmRepInsertRequest,
    ItmRepInsertResponse,
)

router = APIRouter(
    prefix="/cd/item-rep",
    tags=["Code - 품목군관리"],
)


@router.post("", response_model=ItmRepInsertResponse)
def insert_item_rep(
    payload: ItmRepInsertRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ItmRepInsertService.insert_item_rep(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        payload=payload,
    )
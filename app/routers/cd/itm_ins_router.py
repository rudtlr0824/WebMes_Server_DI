from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.schemas.cd.itm_ins_schema import (
    ItmInsRequest,
    ItmInsResponse,
)
from app.services.cd.itm_ins_service import ItmInsService


router = APIRouter(
    prefix="/cd/item",
    tags=["Code - 품목마스터관리"],
)


@router.post("", response_model=ItmInsResponse)
def insert_item(
    payload: ItmInsRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ItmInsService.insert_item(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        payload=payload,
    )
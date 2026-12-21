from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.cd.bom_ins_service import BomInsertService
from app.schemas.cd.bom_ins_schema import (
    BomInsertRequest,
    BomInsertResponse,
)

router = APIRouter(
    prefix="/cd/bom",
    tags=["Code - BOM 관리"],
)


@router.post("", response_model=BomInsertResponse)
def insert_bom(
    payload: BomInsertRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return BomInsertService.insert_bom(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        payload=payload,
    )
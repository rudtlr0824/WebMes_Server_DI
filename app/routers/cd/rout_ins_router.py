from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.cd.rout_ins_service import RoutInsertService
from app.schemas.cd.rout_ins_schema import (
    RoutInsertRequest,
    RoutInsertResponse,
)

router = APIRouter(
    prefix="/cd/rout",
    tags=["Code - 공정코드관리"],
)


@router.post("", response_model=RoutInsertResponse)
def insert_rout(
    payload: RoutInsertRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return RoutInsertService.insert_rout(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        payload=payload,
    )
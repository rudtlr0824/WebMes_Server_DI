from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.cd.eq_ins_service import EqInsertService
from app.schemas.cd.eq_ins_schema import (
    EqInsertRequest,
    EqInsertResponse,
)

router = APIRouter(
    prefix="/cd/eq",
    tags=["Code - 설비코드관리"],
)


@router.post("", response_model=EqInsertResponse)
def insert_eq(
    payload: EqInsertRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return EqInsertService.insert_eq(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        payload=payload,
    )
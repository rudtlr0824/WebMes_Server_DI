from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.cd.eq_mold_ins_service import EqMoldInsertService
from app.schemas.cd.eq_mold_ins_schema import (
    EqMoldInsertRequest,
    EqMoldInsertResponse,
)

router = APIRouter(
    prefix="/cd/eq-mold",
    tags=["Code - 설비금형연계관리"],
)


@router.post("", response_model=EqMoldInsertResponse)
def insert_eq_mold(
    payload: EqMoldInsertRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return EqMoldInsertService.insert_eq_mold(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        payload=payload,
    )
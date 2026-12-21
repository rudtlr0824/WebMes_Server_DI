from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.cd.mold_ins_service import MoldInsertService
from app.schemas.cd.mold_ins_schema import (
    MoldInsertRequest,
    MoldInsertResponse,
)

router = APIRouter(
    prefix="/cd/mold",
    tags=["Code - 금형코드관리"],
)


@router.post("", response_model=MoldInsertResponse)
def insert_mold(
    payload: MoldInsertRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return MoldInsertService.insert_mold(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        payload=payload,
    )
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.sys.usr_ins_service import UsrInsService
from app.schemas.sys.usr_ins_schema import (
    UsrInsRequest,
    UsrInsResponse,
)

router = APIRouter(
    prefix="/sys/user",
    tags=["SYS - 사용자관리"],
)


@router.post("", response_model=UsrInsResponse)
def insert_user(
    payload: UsrInsRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return UsrInsService.insert_user(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        payload=payload,
    )

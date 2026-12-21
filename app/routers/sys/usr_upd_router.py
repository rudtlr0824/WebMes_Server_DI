from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.schemas.sys.usr_upd_schema import (
    UsrUpdRequest,
    UsrUpdResponse,
)
from app.services.sys.usr_upd_service import UsrUpdService


router = APIRouter(
    prefix="/sys/user",
    tags=["SYS - 사용자관리"],
)


@router.put("/{usr_id}", response_model=UsrUpdResponse)
def update_user(
    usr_id: str,
    payload: UsrUpdRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return UsrUpdService.update_user(
        db=db,
        chnl_cd=current_user["chnlCd"],
        usr_id=usr_id,
        login_usr_id=current_user["usrId"],
        payload=payload,
    )
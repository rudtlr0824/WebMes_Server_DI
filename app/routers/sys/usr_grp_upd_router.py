from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.sys.usr_grp_upd_service import UsrGrpUpdateService
from app.schemas.sys.usr_grp_upd_schema import (
    UsrGrpUpdateRequest,
    UsrGrpUpdateResponse,
)

router = APIRouter(
    prefix="/sys/group",
    tags=["SYS - 사용자관리"],
)


@router.put("", response_model=UsrGrpUpdateResponse)
def update_group(
    payload: UsrGrpUpdateRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return UsrGrpUpdateService.update_group(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        payload=payload,
    )
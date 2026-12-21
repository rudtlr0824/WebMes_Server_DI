from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.sys.sys_cd_upd_service import SysCdUpdateService
from app.schemas.sys.sys_cd_upd_schema import (
    SysCdUpdateRequest,
    SysCdUpdateResponse,
)

router = APIRouter(
    prefix="/sys/code",
    tags=["SYS - 시스템코드관리"],
)


@router.put("", response_model=SysCdUpdateResponse)
def update_sys_cd(
    payload: SysCdUpdateRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return SysCdUpdateService.update_sys_cd(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        payload=payload,
    )
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.sys.sys_cd_dtl_upd_service import SysCdDtlUpdateService
from app.schemas.sys.sys_cd_dtl_upd_schema import (
    SysCdDtlUpdateRequest,
    SysCdDtlUpdateResponse,
)

router = APIRouter(
    prefix="/sys/code/detail",
    tags=["SYS - 시스템코드관리"],
)


@router.put("", response_model=SysCdDtlUpdateResponse)
def update_sys_cd_detail(
    payload: SysCdDtlUpdateRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return SysCdDtlUpdateService.update_sys_cd_detail(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        payload=payload,
    )
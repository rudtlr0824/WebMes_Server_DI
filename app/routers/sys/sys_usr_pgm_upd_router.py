from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.sys.sys_usr_pgm_upd_service import SysUsrPgmUpdateService
from app.schemas.sys.sys_usr_pgm_upd_schema import (
    SysUsrPgmUpdateRequest,
    SysUsrPgmUpdateResponse,
)

router = APIRouter(
    prefix="/sys/user-program",
    tags=["SYS - 사용자 메뉴관리"],
)


@router.put("", response_model=SysUsrPgmUpdateResponse)
def update_user_program(
    payload: List[SysUsrPgmUpdateRequest],
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return SysUsrPgmUpdateService.update_user_program(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        payload=payload,
    )
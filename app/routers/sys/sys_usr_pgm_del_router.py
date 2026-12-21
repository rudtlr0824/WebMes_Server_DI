from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.sys.sys_usr_pgm_del_service import SysUsrPgmDeleteService
from app.schemas.sys.sys_usr_pgm_del_schema import (
    SysUsrPgmDeleteRequest,
    SysUsrPgmDeleteResponse,
)

router = APIRouter(
    prefix="/sys/user-program",
    tags=["SYS - 사용자 메뉴관리"],
)


@router.delete("", response_model=SysUsrPgmDeleteResponse)
def delete_user_program(
    payload: SysUsrPgmDeleteRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return SysUsrPgmDeleteService.delete_user_program(
        db=db,
        chnl_cd=current_user["chnlCd"],
        payload=payload,
    )
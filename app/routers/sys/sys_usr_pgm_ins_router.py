from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.sys.sys_usr_pgm_ins_service import SysUsrPgmInsertService
from app.schemas.sys.sys_usr_pgm_ins_schema import (
    SysUsrPgmInsertRequest,
    SysUsrPgmInsertResponse,
)

router = APIRouter(
    prefix="/sys/user-program",
    tags=["SYS - 사용자 메뉴관리"],
)


@router.post("", response_model=SysUsrPgmInsertResponse)
def insert_user_program(
    payload: SysUsrPgmInsertRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return SysUsrPgmInsertService.insert_user_program(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        payload=payload,
    )
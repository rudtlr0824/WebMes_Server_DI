from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.sys.sys_cd_ins_service import (
    DuplicateCodeError,
    SysCdInsertService,
)
from app.schemas.sys.sys_cd_ins_schema import (
    SysCdInsertRequest,
    SysCdInsertResponse,
)

router = APIRouter(
    prefix="/sys/code",
    tags=["SYS - 시스템코드관리"],
)


@router.post("", response_model=SysCdInsertResponse)
def insert_sys_cd(
    payload: SysCdInsertRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        return SysCdInsertService.insert_sys_cd(
            db=db,
            chnl_cd=current_user["chnlCd"],
            login_usr_id=current_user["usrId"],
            payload=payload,
        )
    except DuplicateCodeError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc

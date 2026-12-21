from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.sys.sys_cd_dtl_ins_service import (
    DuplicateCodeError,
    SysCdDtlInsertService,
)
from app.schemas.sys.sys_cd_dtl_ins_schema import (
    SysCdDtlInsertRequest,
    SysCdDtlInsertResponse,
)

router = APIRouter(
    prefix="/sys/code/detail",
    tags=["SYS - 시스템코드관리"],
)


@router.post("", response_model=SysCdDtlInsertResponse)
def insert_sys_cd_detail(
    payload: SysCdDtlInsertRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        return SysCdDtlInsertService.insert_sys_cd_detail(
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

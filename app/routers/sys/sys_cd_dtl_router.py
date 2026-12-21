from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.sys.sys_cd_dtl_service import SysCdDtlService
from app.schemas.sys.sys_cd_dtl_schema import SysCdDtlResponse

router = APIRouter(
    prefix="/sys/code/detail",
    tags=["SYS - 시스템코드관리"],
)


@router.get("/{clss_tp_cd}", response_model=list[SysCdDtlResponse])
def get_sys_cd_detail(
    clss_tp_cd: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return SysCdDtlService.get_sys_cd_dtl(
        db=db,
        chnl_cd=current_user["chnlCd"],
        clss_tp_cd=clss_tp_cd,
    )
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.sys.sys_cd_service import SysCdService
from app.schemas.sys.sys_cd_schema import SysCdListResponse

router = APIRouter(
    prefix="/sys/code",
    tags=["SYS - 시스템코드관리"],
)


@router.get("", response_model=list[SysCdListResponse])
def get_sys_cd_list(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return SysCdService.get_sys_cd_list(
        db=db,
        chnl_cd=current_user["chnlCd"],
    )
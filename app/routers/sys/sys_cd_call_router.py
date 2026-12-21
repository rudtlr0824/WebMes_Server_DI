from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.sys.sys_cd_call_service import SysCdCallService
from app.schemas.sys.sys_cd_call_schema import SysCdCallResponse

router = APIRouter(
    prefix="/sys/code",
    tags=["SYS - 콤보조회"],
)


@router.get("/{clss_tp_cd}", response_model=SysCdCallResponse)
def get_code_list(
    clss_tp_cd: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return SysCdCallService.get_code_list(
        db=db,
        chnl_cd=current_user["chnlCd"],
        clss_tp_cd=clss_tp_cd,
    )
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
# ✅ 프로젝트 표준 DB 경로
from app.db.session import get_db

# ✅ 프로젝트 표준 인증 경로
from app.core.dependencies import get_current_user
from app.services.cd.co_upd_service import CoUpdateService
# ✅ 스키마는 schemas 폴더에서 import 해야 함
from app.schemas.cd.co_upd_schema import (
    CoUpdateRequest,
    CoUpdateResponse,
)

router = APIRouter(
    prefix="/cd/co",
    tags=["Code - 거래처관리"]
)

@router.put("")
def update_co(
    payload: CoUpdateRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    return CoUpdateService.update_co(
        db=db,
        payload=payload,
        chnl_cd=current_user["chnlCd"],      
        login_usr_id=current_user["usrId"]
    )
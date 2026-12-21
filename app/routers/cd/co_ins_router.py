from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

# ✅ 프로젝트 표준 DB 경로
from app.db.session import get_db

# ✅ 프로젝트 표준 인증 경로
from app.core.dependencies import get_current_user

# ✅ 서비스 경로는 services
from app.services.cd.co_ins_service import CoInsertService

# ✅ 스키마는 schemas 폴더에서 import 해야 함
from app.schemas.cd.co_ins_schema import (
    CoInsertRequest,
    CoInsertResponse,
)

router = APIRouter(
    prefix="/cd/co",
    tags=["Code - 거래처관리"]
)


@router.post("", response_model=CoInsertResponse)
def insert_co(
    payload: CoInsertRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """
    거래처 등록 API
    - 로그인 사용자 기준 CHNL_CD 자동 주입
    - CRE_USR_ID / UPD_USR_ID 자동 세팅
    """

    return CoInsertService.insert_co(
        db=db,
        chnl_cd=current_user["chnlCd"],      
        login_usr_id=current_user["usrId"],  
        payload=payload,
    )
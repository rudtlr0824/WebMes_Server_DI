from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

# ✅ 프로젝트 표준 DB 경로
from app.db.session import get_db

# ✅ 프로젝트 표준 인증 경로
from app.core.dependencies import get_current_user

# ✅ 서비스 경로는 services
from app.services.cd.co_list_service import CoListService
from app.schemas.cd.co_list_schema import CoListResponse

router = APIRouter(
    prefix="/cd/co",
    tags=["Code - 거래처관리"]
)


@router.get("", response_model=list[CoListResponse])
def get_co(
    co_no: str | None = Query(None, description="거래처코드"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    return CoListService.get_co(
        db=db,
        chnl_cd=current_user["chnlCd"],
        co_no=co_no
    )
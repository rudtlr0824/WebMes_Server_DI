from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.sal.trd_stmt_schema import TrdStmtResponse
from app.services.sal.trd_stmt_service import TrdStmtService


router = APIRouter(
    prefix="/sal/trd/stmt",
    tags=["SAL - 거래명세서 발행"],
)


@router.get(
    "/list",
    response_model=TrdStmtResponse,
    summary="Get Trade Statement List",
    description="출고일자 및 거래처 조건에 따라 거래명세서 발행 대상 판매출고 목록을 조회합니다.",
)
def trd_stmt_list(
    fm_dt: date = Query(..., alias="fmDt", description="출고 시작일자 (YYYY-MM-DD)"),
    to_dt: date = Query(..., alias="toDt", description="출고 종료일자 (YYYY-MM-DD)"),
    co_no: str | None = Query(default=None, alias="coNo", max_length=50, description="거래처코드. 미입력 시 전체 조회"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> TrdStmtResponse:
    if not current_user.get("chnlCd"):
        raise HTTPException(status_code=401, detail="로그인 정보에서 채널코드를 확인할 수 없습니다.")

    try:
        items = TrdStmtService.get_list(
            db=db,
            chnl_cd=current_user["chnlCd"],
            fm_dt=fm_dt,
            to_dt=to_dt,
            co_no=co_no,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return TrdStmtResponse(items=items)

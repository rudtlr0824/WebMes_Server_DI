from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.sal.clt_bil_mst_schema import CltBilMstResponse
from app.services.sal.clt_bil_mst_service import CltBilMstService


router = APIRouter(
    prefix="/sal/clt/bil/mst",
    tags=["SAL - 수금관리"],
)


@router.get(
    "/list",
    response_model=CltBilMstResponse,
    summary="Get Collection Sales Order List",
    description="수주일자 및 거래처 조건에 따라 수금관리 대상 수주 목록과 수주금액, 기수금액, 미수잔액, 수금상태를 조회합니다.",
)
def clt_bil_mst_list(
    fm_dt: date = Query(..., alias="fmDt", description="수주 시작일자 (YYYY-MM-DD)"),
    to_dt: date = Query(..., alias="toDt", description="수주 종료일자 (YYYY-MM-DD)"),
    co_no: str | None = Query(default=None, alias="coNo", max_length=50, description="거래처코드. 미입력 시 전체 조회"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> CltBilMstResponse:
    if not current_user.get("chnlCd"):
        raise HTTPException(status_code=401, detail="로그인 정보에서 채널코드를 확인할 수 없습니다.")

    try:
        items = CltBilMstService.get_list(
            db=db,
            chnl_cd=current_user["chnlCd"],
            fm_dt=fm_dt,
            to_dt=to_dt,
            co_no=co_no,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return CltBilMstResponse(items=items)

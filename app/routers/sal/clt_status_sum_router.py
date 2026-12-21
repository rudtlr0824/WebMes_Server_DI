from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.sal.clt_status_sum_schema import CltStatusSumResponse
from app.services.sal.clt_status_sum_service import CltStatusSumService


router = APIRouter(prefix="/sal/clt/status", tags=["SAL - 수금현황"])


CUSTOMER_EXAMPLE = {'totalPrevRmnAmt': '0.000', 'totalSaleAmt': '100000.000', 'totalCltAmt': '7013000.000', 'totalDcAmt': '1300.000', 'totalRmnAmt': '-6914300.000', 'coCnt': 1}
ALL_EXAMPLE = {'totalPrevRmnAmt': '2880.000', 'totalSaleAmt': '100000.000', 'totalCltAmt': '7013000.000', 'totalDcAmt': '1300.000', 'totalRmnAmt': '-6911420.000', 'coCnt': 2}


@router.get("/summary", response_model=CltStatusSumResponse, summary="Get Collection Status Summary",
    description="월별 채권현황 KPI 6개를 단일 객체로 반환합니다. 전월말 잔액 + 당기 부가세 포함 출고매출 - 당기 실제 수금 - 당기 할인 = 당월말 잔액이며 계산은 DB에서 수행합니다. 음수도 그대로 반환합니다. 호출 예: GET /sal/clt/status/summary?ym=2026-10&coNo=PRS-C001&areaCd=100 또는 GET /sal/clt/status/summary?ym=2026-10",
    responses={200: {"content": {"application/json": {"examples": {
        "customer": {"summary": "특정 거래처 (ym=2026-10&coNo=PRS-C001&areaCd=100)", "value": CUSTOMER_EXAMPLE},
        "all": {"summary": "전체 거래처 (ym=2026-10)", "value": ALL_EXAMPLE},
    }}}}},
)

def clt_status_sum(
    ym: str = Query(..., pattern=r"^([0-9]{3}[1-9]|[0-9]{2}[1-9][0-9]|[0-9][1-9][0-9]{2}|[1-9][0-9]{3})-(0[1-9]|1[0-2])$", description="조회년월 (YYYY-MM), 날짜 범위가 아닌 단일 월", examples=["2026-10"]),
    co_no: str | None = Query(None, alias="coNo", max_length=20, description="거래처코드. 미입력 시 전체", examples=["PRS-C001"]),
    area_cd: str | None = Query(None, alias="areaCd", max_length=20, description="영업지역코드. 미입력 시 전체", examples=["100"]),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> CltStatusSumResponse:
    if not current_user.get("chnlCd"):
        raise HTTPException(status_code=401, detail="로그인 정보에서 채널코드를 확인할 수 없습니다.")
    try:
        result = CltStatusSumService.get_summary(db=db, chnl_cd=current_user["chnlCd"], ym=ym, co_no=co_no, area_cd=area_cd)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return result

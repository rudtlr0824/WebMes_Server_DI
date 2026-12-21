from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.sal.clt_status_co_mon_list_schema import CltStatusCoMonListResponse
from app.services.sal.clt_status_co_mon_list_service import CltStatusCoMonListService


router = APIRouter(prefix="/sal/clt/status", tags=["SAL - 수금현황"])


@router.get("/co/month/list", response_model=CltStatusCoMonListResponse, summary="Get Collection Customer Monthly Status List",
    description="거래처별 월간 채권현황입니다. 전월잔액, 당월 부가세 포함 출고매출, 실제 수금, 할인 및 월말 잔액을 DB 결과 그대로 반환합니다. 음수 잔액도 허용합니다. 호출 예: GET /sal/clt/status/co/month/list?ym=2026-10&coNo=PRS-C001&areaCd=100")
def clt_status_co_mon_list(
    ym: str = Query(..., pattern=r"^([0-9]{3}[1-9]|[0-9]{2}[1-9][0-9]|[0-9][1-9][0-9]{2}|[1-9][0-9]{3})-(0[1-9]|1[0-2])$", description="조회년월 (YYYY-MM), 날짜 범위가 아닌 단일 월", examples=["2026-10"]),
    co_no: str | None = Query(None, alias="coNo", max_length=20, description="거래처코드. 미입력 시 전체", examples=["PRS-C001"]),
    area_cd: str | None = Query(None, alias="areaCd", max_length=20, description="영업지역코드. 미입력 시 전체", examples=["100"]),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> CltStatusCoMonListResponse:
    if not current_user.get("chnlCd"):
        raise HTTPException(status_code=401, detail="로그인 정보에서 채널코드를 확인할 수 없습니다.")
    try:
        result = CltStatusCoMonListService.get_list(db=db, chnl_cd=current_user["chnlCd"], ym=ym, co_no=co_no, area_cd=area_cd)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return CltStatusCoMonListResponse(items=result)

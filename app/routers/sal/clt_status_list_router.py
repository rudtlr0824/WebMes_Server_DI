from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.sal.clt_status_list_schema import CltStatusListResponse
from app.services.sal.clt_status_list_service import CltStatusListService


router = APIRouter(prefix="/sal/clt/status", tags=["SAL - 수금현황"])


@router.get("/list", response_model=CltStatusListResponse, summary="Get Collection Status List",
    description="조회월 말 기준 수주별 채권현황을 조회합니다. slAmt는 원래 수주금액, totalSaleAmt는 누적 실제 출고매출입니다. 실제 수금과 할인은 별도로 반환하고 잔액·상태는 DB 계산 결과를 유지합니다. 호출 예: GET /sal/clt/status/list?ym=2026-10&coNo=PRS-C001&areaCd=100")
def clt_status_list(
    ym: str = Query(..., pattern=r"^([0-9]{3}[1-9]|[0-9]{2}[1-9][0-9]|[0-9][1-9][0-9]{2}|[1-9][0-9]{3})-(0[1-9]|1[0-2])$", description="조회년월 (YYYY-MM), 날짜 범위가 아닌 단일 월", examples=["2026-10"]),
    co_no: str | None = Query(None, alias="coNo", max_length=20, description="거래처코드. 미입력 시 전체", examples=["PRS-C001"]),
    area_cd: str | None = Query(None, alias="areaCd", max_length=20, description="영업지역코드. 미입력 시 전체", examples=["100"]),
    clt_st: str = Query("A", alias="cltSt", pattern="^[ANPCOZ]$", description="수금상태: A 전체, N 미수, P 부분수금, C 완납, O 초과수금, Z 금액없음", examples=["A"]),
    sl_usr_id: str | None = Query(None, alias="slUsrId", max_length=50, description="수주 담당자 ID. 미입력 시 전체", examples=["SY"]),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> CltStatusListResponse:
    if not current_user.get("chnlCd"):
        raise HTTPException(status_code=401, detail="로그인 정보에서 채널코드를 확인할 수 없습니다.")
    try:
        result = CltStatusListService.get_list(db=db, chnl_cd=current_user["chnlCd"], ym=ym, co_no=co_no, area_cd=area_cd, clt_st=clt_st, sl_usr_id=sl_usr_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return CltStatusListResponse(items=result)

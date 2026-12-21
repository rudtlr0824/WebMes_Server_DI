from fastapi import APIRouter, Depends, HTTPException, Path, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.sal.clt_status_hist_schema import CltStatusHistResponse
from app.services.sal.clt_status_hist_service import CltStatusHistService


router = APIRouter(prefix="/sal/clt/status", tags=["SAL - 수금현황"])


@router.get("/history/{slRlseNo}", response_model=CltStatusHistResponse, summary="Get Collection Status History",
    description="로그인 채널과 선택 수주번호로 수금이력을 조회합니다. ym 입력 시 해당 월 말일까지, 생략 시 전체 기간을 조회합니다. 수주별 실제 수금·할인·채권 감소액과 수금번호 전체 금액을 구분합니다. 정렬은 프로시저 결과를 유지합니다. cltAmt는 선택 수주의 적용금액이며 mstCltAmt는 수금번호 전체 금액입니다. 호출 예: GET /sal/clt/status/history/S261007-0002?ym=2026-10")
def clt_status_hist(
    sl_rlse_no: str = Path(..., alias="slRlseNo", min_length=1, max_length=50, description="선택한 수주번호", examples=["S261007-0002"]),
    ym: str | None = Query(None, pattern=r"^([0-9]{3}[1-9]|[0-9]{2}[1-9][0-9]|[0-9][1-9][0-9]{2}|[1-9][0-9]{3})-(0[1-9]|1[0-2])$", description="조회년월 (YYYY-MM). 입력 시 해당 월 말일까지, 생략 시 전체 기간", examples=["2026-10"]),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> CltStatusHistResponse:
    if not current_user.get("chnlCd"):
        raise HTTPException(status_code=401, detail="로그인 정보에서 채널코드를 확인할 수 없습니다.")
    try:
        result = CltStatusHistService.get_history(db=db, chnl_cd=current_user["chnlCd"], sl_rlse_no=sl_rlse_no, ym=ym)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return CltStatusHistResponse(items=result)

from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.inaud.comm_itm_rqst_status_schema import CommItmRqstStatusResponse, STATUS_EXAMPLE
from app.services.inaud.comm_itm_rqst_status_service import CommItmRqstStatusService

router = APIRouter(prefix="/comm/item/request/status", tags=["INAUD - 자재청구 현황"], responses={
    400: {"description": "날짜 범위 또는 SQL 업무 오류"},
    401: {"description": "인증 또는 로그인 채널 정보 오류"},
    500: {"description": "DB 또는 시스템 오류. 시스템 상세는 공개하지 않음"},
})


def authenticated_channel(current_user=Depends(get_current_user)):
    channel = current_user.get("chnlCd")
    if not isinstance(channel, str) or not channel.strip() or len(channel) > 50:
        raise HTTPException(status_code=401, detail="로그인 채널 정보를 확인할 수 없습니다.")
    return channel


@router.get("", response_model=CommItmRqstStatusResponse, summary="자재청구 현황 조회",
            description="청구마스터 RQST_DT 기준 기간(시작·종료 당일 포함) 조회. 날짜 미입력은 전체, 한쪽만 입력 가능. 불출이력이 없는 청구상세도 반환하며 insrlNo/insrlSeq는 null, inaudQty는 0입니다. 여러 회차는 각각 별도 행이고 rmnQty는 전체 IBM 누적 기준의 현재 잔량입니다. 예시는 두 회차 합계 8 중 한 회차 3을 표시합니다.",
            responses={200: {"content": {"application/json": {"example": STATUS_EXAMPLE}}}})
def get_status(
    db: Annotated[Session, Depends(get_db)],
    channel: Annotated[str, Depends(authenticated_channel)],
    fmDt: date | None = Query(default=None, description="청구등록 시작일 YYYY-MM-DD", examples=["2026-10-01"]),
    toDt: date | None = Query(default=None, description="청구등록 종료일 YYYY-MM-DD", examples=["2026-10-31"]),
):
    return CommItmRqstStatusResponse(data=CommItmRqstStatusService.get_list(db=db, channel=channel, fm_dt=fmDt, to_dt=toDt))

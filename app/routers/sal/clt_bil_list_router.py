from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.sal.clt_bil_list_schema import CltBilListResponse
from app.services.sal.clt_bil_list_service import CltBilListService


router = APIRouter(
    prefix="/sal/clt/bil",
    tags=["SAL - 수금관리"],
)


@router.get(
    "/list",
    response_model=CltBilListResponse,
    summary="Get Collection List",
    description="수금일자 기간, 거래처, 수금번호 및 영업지역 조건으로 등록된 수금 내역 목록을 조회합니다. 수금번호당 1행을 반환합니다.",
)
def clt_bil_list_list(
    fm_dt: date = Query(..., alias="fmDt", description="수금 시작일자 (YYYY-MM-DD, CLT_BIL_DT 기준)"),
    to_dt: date = Query(..., alias="toDt", description="수금 종료일자 (YYYY-MM-DD, CLT_BIL_DT 기준)"),
    co_no: str | None = Query(default=None, alias="coNo", max_length=20, description="거래처코드. 미입력 시 전체 조회"),
    clt_bil_no: str | None = Query(default=None, alias="cltBilNo", max_length=20, description="수금번호 부분 검색. 미입력 시 전체 조회"),
    area_cd: str | None = Query(default=None, alias="areaCd", max_length=20, description="영업지역코드. 미입력 시 전체 조회"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> CltBilListResponse:
    if not current_user.get("chnlCd"):
        raise HTTPException(status_code=401, detail="로그인 정보에서 채널코드를 확인할 수 없습니다.")

    try:
        items = CltBilListService.get_list(
            db=db,
            chnl_cd=current_user["chnlCd"],
            fm_dt=fm_dt,
            to_dt=to_dt,
            co_no=co_no,
            clt_bil_no=clt_bil_no,
            area_cd=area_cd,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return CltBilListResponse(items=items)

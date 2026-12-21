import json
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.exceptions import RequestValidationError
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.sal.trd_stmt_print_schema import RlseCmdPrintReq, RlseCmdPrintRes
from app.services.sal.trd_stmt_print_service import RlseCmdPrintService


router = APIRouter(prefix="/sal/rlse/cmd", tags=["SAL - 거래명세서 발행"])


def print_query(
    fm_dt: date = Query(..., alias="fmDt", description="조회 시작일자 (YYYY-MM-DD)", examples=["2026-01-01"]),
    to_dt: date = Query(..., alias="toDt", description="조회 종료일자 (YYYY-MM-DD)", examples=["2026-12-31"]),
    co_no: str = Query(..., alias="coNo", max_length=20, description="필수 거래처코드", examples=["PRS-C001"]),
    area_cd: str | None = Query(None, alias="areaCd", max_length=20, description="영업지역코드. 전체 조회 시 생략", examples=["100"]),
    selected_rows: str | None = Query(
        None, alias="selectedRows",
        description='선택행 JSON 배열 문자열. 전체 조회 시 생략. 예: [{"rlseCmdNo":"DO261020","rlseCmdSeq":1}]',
        openapi_examples={
            "all": {"summary": "거래처별 전체 조회 (생략 또는 null)", "value": "null"},
            "one": {"summary": "출고지시 1행 선택", "value": '[{"rlseCmdNo":"DO261020","rlseCmdSeq":1}]'},
            "multiple": {"summary": "출고지시 다중 선택", "value": '[{"rlseCmdNo":"DO261020","rlseCmdSeq":1},{"rlseCmdNo":"DO261020","rlseCmdSeq":2}]'},
        },
    ),
) -> RlseCmdPrintReq:
    try:
        rows = None if selected_rows is None else json.loads(selected_rows)
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=422, detail="selectedRows는 올바른 JSON 배열 문자열이어야 합니다.") from exc
    try:
        return RlseCmdPrintReq(fmDt=fm_dt, toDt=to_dt, coNo=co_no, areaCd=area_cd, selectedRows=rows)
    except ValidationError as exc:
        errors = [{**error, "loc": ("query", *error["loc"])} for error in exc.errors()]
        raise RequestValidationError(errors) from exc


@router.get(
    "/print", response_model=RlseCmdPrintRes, summary="Get Sales Statement Issue Data",
    description="거래처와 출고지시일자 조건으로 거래명세서 발행 데이터를 조회하거나 선택한 출고지시 내역만 조회합니다. 영업지역 전체 조회 시 areaCd를 생략합니다. 선택행은 selectedRows에 JSON 배열 문자열로 전달합니다.",
)
def rlse_cmd_print(
    payload: RlseCmdPrintReq = Depends(print_query),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> RlseCmdPrintRes:
    if not current_user.get("chnlCd") or not current_user["chnlCd"].strip():
        raise HTTPException(status_code=401, detail="로그인 정보에서 채널코드를 확인할 수 없습니다.")
    try:
        items = RlseCmdPrintService.get_list(db=db, chnl_cd=current_user["chnlCd"], payload=payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return RlseCmdPrintRes(items=items)

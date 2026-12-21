from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.inaud.comm_itm_out_schema import (
    Code, CommItmOutDeleteResult, CommItmOutDetailListResult, CommItmOutHistoryListResult, CommItmOutIssueInput,
    IssueNumber, CommItmOutIssueResult, CommItmOutMasterListResult,
    MASTER_EXAMPLE, DETAIL_EXAMPLE, HISTORY_EXAMPLE, ISSUE_EXAMPLE, DELETE_EXAMPLE,
)
from app.services.inaud.comm_itm_out_service import CommItmOutService

router = APIRouter(prefix="/comm/item/out", tags=["INAUD - 자재청구 출고"], responses={
    400: {"description": "SQL 업무 오류(잔량초과, 재고부족, 마감, 대상없음 등). detail에 안전한 메시지 반환"},
    401: {"description": "인증 또는 로그인 채널·사용자 정보 오류"},
    500: {"description": "DB 시스템 또는 프로시저 응답 계약 오류"},
})
Db = Annotated[Session, Depends(get_db)]


def identity(current_user=Depends(get_current_user)):
    channel, user = current_user.get("chnlCd"), current_user.get("usrId")
    if not isinstance(channel, str) or not isinstance(user, str) or not channel.strip() or not user.strip() or len(channel) > 50 or len(user) > 20:
        raise HTTPException(status_code=401, detail="로그인 채널 또는 사용자 정보를 확인할 수 없습니다.")
    return channel, user


Identity = Annotated[tuple[str, str], Depends(identity)]


def example(value):
    return {200: {"content": {"application/json": {"example": value}}}}


@router.get("", response_model=CommItmOutMasterListResult, summary="자재청구 출고 마스터 조회", responses=example(MASTER_EXAMPLE),
            description="청구일자 기간 및 청구번호·부서ID·요청자ID 부분검색. 미입력 시 전체기간. 합계에는 서로 다른 단위가 포함될 수 있으므로 실제 출고는 상세 잔량 기준입니다.")
def get_list(db: Db, auth: Identity,
             fmDt: date | None = Query(default=None, description="청구 시작일", examples=["2026-10-01"]),
             toDt: date | None = Query(default=None, description="청구 종료일(당일 포함)", examples=["2026-10-31"]),
             search: str | None = Query(default=None, max_length=200, examples=["DO261028-0001"])):
    return CommItmOutMasterListResult(data=CommItmOutService.get_list(db=db, channel=auth[0], fm_dt=fmDt, to_dt=toDt, search=search))


@router.get("/detail", response_model=CommItmOutDetailListResult, summary="자재청구 출고 상세 품목 조회", responses=example(DETAIL_EXAMPLE),
            description="rqstItmQty/outQty/rmnQty는 읽기 전용. 이번 수량은 화면의 별도 issueQty에 입력하고 POST items[].outQty로 전송합니다. outPossFlg=Y는 재고 충분 여부가 아닙니다. 조회 결과 없음은 data=[].")
def get_detail(db: Db, auth: Identity, rqstItmNo: Annotated[Code, Query(examples=["DO261028-0001"])]):
    return CommItmOutDetailListResult(data=CommItmOutService.get_list(db=db, channel=auth[0], kind="detail", number=rqstItmNo))


@router.post("", response_model=CommItmOutIssueResult, summary="자재청구 출고등록", responses=example(ISSUE_EXAMPLE),
             description="여러 품목을 하나의 출고번호로 등록합니다. 이번 출고수량은 정수만 허용하며 SQL이 최종 잔량·재고를 검증합니다. 성공 후 마스터·상세·이력을 재조회하세요. 자동 재시도하지 않습니다.")
def insert(payload: CommItmOutIssueInput, db: Db, auth: Identity):
    return CommItmOutService.insert(db=db, channel=auth[0], user=auth[1], payload=payload)


@router.get("/history", response_model=CommItmOutHistoryListResult, summary="자재청구 출고불출내역 조회", responses=example(HISTORY_EXAMPLE),
            description="선택한 기간의 회차별 출고상세를 반환합니다. 날짜 미입력 시 전체기간입니다. inaudQty는 해당 회차 수량, rmnQty는 전체 IBM 이력을 반영한 현재 잔량입니다. 화면 비고는 rqstItmRmk를 사용합니다. 삭제키는 insrlNo+insrlSeq입니다.")
def get_history(db: Db, auth: Identity,
                fmDt: date | None = Query(default=None, description="조회 시작일", examples=["2026-10-01"]),
                toDt: date | None = Query(default=None, description="조회 종료일(당일 포함)", examples=["2026-10-31"])):
    return CommItmOutHistoryListResult(data=CommItmOutService.get_list(
        db=db, channel=auth[0], kind="history", fm_dt=fmDt, to_dt=toDt))


@router.delete("/history", response_model=CommItmOutDeleteResult, summary="자재청구 출고불출내역 삭제", responses=example(DELETE_EXAMPLE),
               description="출고상세 1건 삭제 및 SQL·트리거에 의한 재고/청구잔량 복구. delMastCnt=1은 마지막 상세여서 수불마스터도 삭제됨을 의미합니다. 성공 후 이력·상세·마스터를 재조회하세요.")
def delete_history(db: Db, auth: Identity,
                   insrlNo: Annotated[IssueNumber, Query(examples=["O261028-0001"])],
                   insrlSeq: Annotated[int, Query(ge=1, le=99999, examples=[1])]):
    return CommItmOutService.delete(db=db, channel=auth[0], user=auth[1], number=insrlNo, sequence=insrlSeq)

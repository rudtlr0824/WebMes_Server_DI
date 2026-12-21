from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.inaud.comm_itm_rqst_schema import (
    BatchInput, BatchResult, Code, DeleteResult, DetailInsert, DetailListResult,
    DetailResult, DetailUpdate, MasterInput, MasterListResult, MasterUpdate, WriteResult,
)
from app.services.inaud.comm_itm_rqst_service import CommItmRqstService

router = APIRouter(prefix="/comm/item/request", tags=["INAUD - 자재청구 의뢰등록"], responses={
    400: {"description": "SQL 업무 오류: 대상 없음, 불출로 인한 변경 불가 등. detail에 업무 메시지 반환"},
    401: {"description": "로그인 토큰·세션 또는 채널·사용자 정보 오류"},
    500: {"description": "DB 시스템 오류 또는 프로시저 응답 계약 오류"},
})
Db = Annotated[Session, Depends(get_db)]


def identity(current_user=Depends(get_current_user)):
    channel, user = current_user.get("chnlCd"), current_user.get("usrId")
    if not isinstance(channel, str) or not isinstance(user, str) or not channel.strip() or not user.strip() or len(channel) > 50 or len(user) > 20:
        raise HTTPException(status_code=401, detail="로그인 채널 또는 사용자 정보를 확인할 수 없습니다.")
    return channel, user


Identity = Annotated[tuple[str, str], Depends(identity)]


@router.get("", response_model=MasterListResult, summary="자재청구 의뢰 목록 조회")
def get_list(db: Db, auth: Identity, fmDt: date | None = None, toDt: date | None = None,
             search: str | None = Query(default=None, max_length=200)):
    return MasterListResult(data=CommItmRqstService.get_list(db=db, channel=auth[0], fm_dt=fmDt, to_dt=toDt, search=search))


@router.get("/detail", response_model=DetailListResult, summary="자재청구 상세 품목 조회",
            description="불출수량은 읽기 전용입니다. editableFlg=N인 행은 수정·삭제할 수 없습니다. 없는 청구번호는 빈 목록을 반환합니다.")
def get_detail(db: Db, auth: Identity, rqstItmNo: Annotated[Code, Query()]):
    return DetailListResult(data=CommItmRqstService.get_list(db=db, channel=auth[0], number=rqstItmNo))


def save(db, auth, action, payload):
    return CommItmRqstService.write(db=db, channel=auth[0], user=auth[1], action=action,
                                    values=payload.model_dump() if hasattr(payload, "model_dump") else payload)


@router.post("", response_model=WriteResult, summary="자재청구 마스터 등록",
             description="마스터만 등록합니다. 마스터와 품목을 함께 저장하려면 /batch를 사용하세요. 청구번호는 SQL에서 발급합니다.")
def insert(payload: MasterInput, db: Db, auth: Identity):
    return save(db, auth, "insert", payload)


@router.post("/detail", response_model=DetailResult, summary="자재청구 상세 품목 등록")
def insert_detail(payload: DetailInsert, db: Db, auth: Identity):
    return save(db, auth, "detail_insert", payload)


@router.put("", response_model=WriteResult, summary="자재청구 마스터 수정")
def update(payload: MasterUpdate, db: Db, auth: Identity):
    return save(db, auth, "update", payload)


@router.put("/detail", response_model=DetailResult, summary="자재청구 상세 품목 수정")
def update_detail(payload: DetailUpdate, db: Db, auth: Identity):
    return save(db, auth, "detail_update", payload)


@router.delete("/detail", response_model=DetailResult, summary="자재청구 상세 품목 삭제")
def delete_detail(db: Db, auth: Identity, rqstItmNo: Annotated[Code, Query()], rqstItmSeq: Annotated[int, Query(ge=1, le=999)]):
    return save(db, auth, "detail_delete", {"rqstItmNo": rqstItmNo, "rqstItmSeq": rqstItmSeq})


@router.delete("", response_model=DeleteResult, summary="자재청구 마스터·상세 전체 삭제")
def delete(db: Db, auth: Identity, rqstItmNo: Annotated[Code, Query()]):
    return save(db, auth, "delete", {"rqstItmNo": rqstItmNo})


@router.post("/batch", response_model=BatchResult, summary="자재청구 마스터·상세 일괄 저장",
             description="rqstItmNo=null이면 신규, 번호가 있으면 수정합니다. 마스터 → 상세 삭제 → 수정 → 추가 순서로 같은 연결·트랜잭션에서 실행하며 실패 시 전체 롤백합니다. 요청에 없는 상세는 보존합니다. 반환 insertedItems는 입력 추가 순서이며 SQL이 발급한 상세순번을 포함합니다.")
def batch(payload: BatchInput, db: Db, auth: Identity):
    return save(db, auth, "batch", payload)

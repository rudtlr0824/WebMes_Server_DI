from datetime import date
from typing import Literal
from fastapi import APIRouter, Body, Depends, HTTPException, Path, Query
from sqlalchemy.orm import Session
from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.sal.sal_rtn_dtl_list_schema import SalRtnDtlListItem
from app.services.sal.sal_rtn_dtl_list_service import SalRtnDtlListService

router = APIRouter(prefix="/sal/return", tags=["SAL - 반품등록"])


@router.get('/detail/{rtn_no}', response_model=list[SalRtnDtlListItem], summary="반품 상세 조회", description="반품 상세 조회. 승인대기 R만 수정·취소 가능. 재고 및 RBS 수불을 생성하지 않습니다.")
def dtl_list(
    rtn_no: str = Path(..., min_length=1, max_length=20, pattern=r".*\S.*", description="반품번호", examples=["QC261021-0001"]),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    if not current_user.get("chnlCd"):
        raise HTTPException(status_code=401, detail="로그인 채널코드와 사용자 ID를 확인할 수 없습니다.")
    return SalRtnDtlListService.get_list(db=db, chnl_cd=current_user["chnlCd"], rtn_no=rtn_no)

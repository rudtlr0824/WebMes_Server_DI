from datetime import date
from typing import Literal
from fastapi import APIRouter, Body, Depends, HTTPException, Path, Query
from sqlalchemy.orm import Session
from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.sal.sal_rtn_del_schema import SalRtnDelRes, SalRtnDelReq
from app.services.sal.sal_rtn_del_service import SalRtnDelService

router = APIRouter(prefix="/sal/return", tags=["SAL - 반품등록"])


@router.delete('/{rtn_no}/{rtn_seq}', response_model=SalRtnDelRes, summary="반품신청 취소", description="반품신청 취소. 승인대기 R만 수정·취소 가능. 재고 및 RBS 수불을 생성하지 않습니다.")
def cancel_return(
    rtn_no: str = Path(..., min_length=1, max_length=20, pattern=r".*\S.*", description="반품번호", examples=["QC261021-0001"]),
    rtn_seq: int = Path(..., gt=0, description="반품순번", examples=[1]),
    payload: SalRtnDelReq = Body(default_factory=SalRtnDelReq),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    if not current_user.get("chnlCd") or not current_user.get("usrId"):
        raise HTTPException(status_code=401, detail="로그인 채널코드와 사용자 ID를 확인할 수 없습니다.")
    return SalRtnDelService.execute(db=db, chnl_cd=current_user["chnlCd"], login_usr_id=current_user["usrId"], payload=payload, rtn_no=rtn_no, rtn_seq=rtn_seq)


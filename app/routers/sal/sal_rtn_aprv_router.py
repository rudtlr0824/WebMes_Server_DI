from datetime import date
from typing import Literal
from fastapi import APIRouter, Body, Depends, HTTPException, Path, Query
from sqlalchemy.orm import Session
from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.sal.sal_rtn_aprv_schema import SalRtnAprvRes, SalRtnAprvReq
from app.services.sal.sal_rtn_aprv_service import SalRtnAprvService

router = APIRouter(prefix="/sal/return", tags=["SAL - 반품 승인관리"])


@router.post("/approval/{rtn_no}/{rtn_seq}", response_model=SalRtnAprvRes, summary="반품 입고승인")
def approve(
    rtn_no: str = Path(..., min_length=1, max_length=20, pattern=r".*\S.*", description="반품번호", examples=["QC261021-0001"]),
    rtn_seq: int = Path(..., gt=0, le=99999, description="반품순번", examples=[1]),
    payload: SalRtnAprvReq | None = Body(None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    if not current_user.get("chnlCd") or not current_user.get("usrId"):
        raise HTTPException(status_code=401, detail="로그인 채널코드와 사용자 ID를 확인할 수 없습니다.")
    return SalRtnAprvService.execute(db=db, chnl_cd=current_user["chnlCd"], login_usr_id=current_user["usrId"], payload=payload, rtn_no=rtn_no, rtn_seq=rtn_seq)

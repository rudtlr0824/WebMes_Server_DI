from __future__ import annotations

from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user

from app.schemas.pur.pur_prc_mtrl_dtl_del_schema import PurPrcMtrlDtlDelRes
from app.services.pur.pur_prc_mtrl_dtl_del_service import PurPrcMtrlDtlDelService

router = APIRouter(
    prefix="/pur/prc/mtrl/dtl",
    tags=["PUR - 매입단가관리"],
)


@router.delete("/{itm_cd}/{itm_bztp_flg}", response_model=PurPrcMtrlDtlDelRes)
def delete_pur_prc_mtrl_dtl(
    itm_cd: str = Path(..., description="품목코드"),
    itm_bztp_flg: str = Path(..., description="품목업태구분"),
    co_no: Optional[str] = Query(None, description="거래처번호(선택)"),
    cng_aply_dt: Optional[date] = Query(None, description="단가적용일자(선택)"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> PurPrcMtrlDtlDelRes:
    return PurPrcMtrlDtlDelService.delete(
        db=db,
        chnl_cd=current_user["chnlCd"],
        itm_cd=itm_cd,
        itm_bztp_flg=itm_bztp_flg,
        co_no=co_no,
        cng_aply_dt=cng_aply_dt,
    )

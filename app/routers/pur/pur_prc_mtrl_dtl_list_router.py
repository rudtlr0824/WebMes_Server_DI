from __future__ import annotations

from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user

from app.schemas.pur.pur_prc_mtrl_dtl_list_schema import PurPrcMtrlDtlListReq, PurPrcMtrlDtlListRes
from app.services.pur.pur_prc_mtrl_dtl_list_service import PurPrcMtrlDtlListService

router = APIRouter(
    prefix="/pur/prc/mtrl/dtl",
    tags=["PUR - 매입단가관리"],
)


@router.get("/{itm_cd}", response_model=PurPrcMtrlDtlListRes)
def pur_prc_mtrl_dtl_list(
    itm_cd: str = Path(..., description="품목코드"),
    co_itm_cd: Optional[str] = Query(None, description="거래처 품목코드(선택)"),
    co_no: Optional[str] = Query(None, description="거래처번호(선택)"),
    cng_aply_dt: Optional[date] = Query(None, description="단가적용일자(선택)"),
    itm_bztp_flg: Optional[str] = Query(None, max_length=1, description="품목업태구분(선택)"),
    only_latest: Optional[bool] = Query(None, description="최신 단가만 조회할지 여부(선택)"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> PurPrcMtrlDtlListRes:
    req = PurPrcMtrlDtlListReq(
        itm_cd=itm_cd,
        co_itm_cd=co_itm_cd,
        co_no=co_no,
        cng_aply_dt=cng_aply_dt,
        itm_bztp_flg=itm_bztp_flg,
        only_latest=only_latest,
    )

    items = PurPrcMtrlDtlListService.get_list(
        db=db,
        chnl_cd=current_user["chnlCd"],
        req=req,
    )
    return PurPrcMtrlDtlListRes(items=items)

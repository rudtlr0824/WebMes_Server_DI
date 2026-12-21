from __future__ import annotations

from datetime import date

from fastapi import APIRouter, Depends, Path
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user

from app.schemas.pur.pur_prc_mtrl_dtl_upd_schema import PurPrcMtrlDtlUpdReq, PurPrcMtrlDtlUpdRes
from app.services.pur.pur_prc_mtrl_dtl_upd_service import PurPrcMtrlDtlUpdService

router = APIRouter(
    prefix="/pur/prc/mtrl/dtl",
    tags=["PUR - 매입단가관리"],
)


@router.put("/{itm_cd}/{co_no}/{cng_aply_dt}/{itm_bztp_flg}", response_model=PurPrcMtrlDtlUpdRes)
def update_pur_prc_mtrl_dtl(
    itm_cd: str = Path(..., description="품목코드"),
    co_no: str = Path(..., description="거래처번호"),
    cng_aply_dt: date = Path(..., description="단가적용일자"),
    itm_bztp_flg: str = Path(..., description="품목업태구분"),
    payload: PurPrcMtrlDtlUpdReq = ...,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> PurPrcMtrlDtlUpdRes:
    return PurPrcMtrlDtlUpdService.update(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        itm_cd=itm_cd,
        co_no=co_no,
        cng_aply_dt=cng_aply_dt,
        itm_bztp_flg=itm_bztp_flg,
        payload=payload,
    )

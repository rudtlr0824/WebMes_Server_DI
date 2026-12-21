from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user

from app.schemas.pur.pur_prc_mtrl_mst_list_schema import PurPrcMtrlMstListReq, PurPrcMtrlMstListRes
from app.services.pur.pur_prc_mtrl_mst_list_service import PurPrcMtrlMstListService

router = APIRouter(
    prefix="/pur/prc/mtrl/mst",
    tags=["PUR - 매입단가관리"],
)


@router.get("/list", response_model=PurPrcMtrlMstListRes)
def pur_prc_mtrl_mst_list(
    itm_grp_clss_cd: Optional[str] = Query(None, max_length=10, description="품목그룹분류코드(선택)"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> PurPrcMtrlMstListRes:
    req = PurPrcMtrlMstListReq(itm_grp_clss_cd=itm_grp_clss_cd)

    items = PurPrcMtrlMstListService.get_list(
        db=db,
        chnl_cd=current_user["chnlCd"],
        req=req,
    )
    return PurPrcMtrlMstListRes(items=items)

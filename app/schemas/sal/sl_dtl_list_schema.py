from __future__ import annotations

from pydantic import BaseModel


# ✅ 수주등록 "라인(품목) 상세" 조회용 Item
class SlDtlListItem(BaseModel):
    rn: int | None = None

    sl_itm_cd: str | None = None
    itm_nm: str | None = None
    itm_sz_nm: str | None = None

    n1st_itm_grp_nm: str | None = None
    mtrl_nm_nm: str | None = None

    sl_itm_qty: float | int | None = None
    sl_itm_prc_val: float | int | None = None
    sl_itm_amt: int | None = None

    sl_itm_rmk: str | None = None

    chnl_cd: str | None = None
    uom_nm: str | None = None

    sl_itm_prc_dc_rt: float | int | None = None

    sl_rlse_no: str | None = None
    sl_rlse_seq: int | None = None
    inReqDt: str | None = None

    clz_flg: str | None = None


class SlDtlListRes(BaseModel):
    items: list[SlDtlListItem] = []

from __future__ import annotations

from typing import List, Optional
from pydantic import BaseModel


class PerRegiListItem(BaseModel):
    rn: Optional[int] = None
    chnl_cd: Optional[str] = None
    lot_div_no: Optional[str] = None
    lot_div_seq: Optional[int] = None

    prod_pln_dt: Optional[str] = None
    sl_pln_qty: Optional[float] = None
    inp_staff_val: Optional[float] = None

    wrk_st_dt: Optional[str] = None
    wrk_end_dt: Optional[str] = None
    make_st_dt: Optional[str] = None
    make_end_dt: Optional[str] = None

    wrk_hrs: Optional[float] = None

    rout_itm_cd: Optional[str] = None
    rout_itm_nm: Optional[str] = None

    rout_cd: Optional[str] = None
    rout_nm: Optional[str] = None

    upd_dt: Optional[str] = None
    dy_ngt_flg: Optional[str] = None

    sl_itm_qty: Optional[float] = None
    tmp_no: Optional[str] = None
    jb_rmk: Optional[str] = None


class PerRegiListResponse(BaseModel):
    items: List[PerRegiListItem]
    count: int
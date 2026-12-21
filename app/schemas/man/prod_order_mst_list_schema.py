from __future__ import annotations

from typing import List, Optional
from pydantic import BaseModel


class ProdOrderMstListItem(BaseModel):
    sl_rlse_no: Optional[str] = None
    sl_rlse_seq: Optional[int] = None

    sl_rlse_dt: Optional[str] = None
    due_dt: Optional[str] = None
    due_fx_dt: Optional[str] = None

    sl_co_cd: Optional[str] = None
    co_nm: Optional[str] = None

    itm_cd: Optional[str] = None
    itm_nm: Optional[str] = None
    itm_sz_nm: Optional[str] = None

    sl_itm_qty: Optional[float] = None
    chnl_cd: Optional[str] = None

    lot_div_seq: Optional[int] = None
    n1st_itm_grp_nm: Optional[str] = None
    mtrl_nm_nm: Optional[str] = None
    itm_qty: Optional[float] = None
    uom_nm: Optional[str] = None

    sl_itm_rmk: Optional[str] = None


class ProdOrderMstListResponse(BaseModel):
    items: List[ProdOrderMstListItem]
    count: int
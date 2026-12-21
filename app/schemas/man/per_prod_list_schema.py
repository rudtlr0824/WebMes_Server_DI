from __future__ import annotations

from typing import List, Optional
from pydantic import BaseModel


class PerProdListItem(BaseModel):
    rn: Optional[int] = None
    prod_pln_dt: Optional[str] = None

    lot_div_no: Optional[str] = None
    lot_div_seq: Optional[int] = None

    prgs_nm: Optional[str] = None

    itm_cd: Optional[str] = None
    itm_nm: Optional[str] = None
    itm_sz_nm: Optional[str] = None

    lot_div_qty: Optional[float] = None
    chnl_cd: Optional[str] = None

    n1st_itm_grp_nm: Optional[str] = None
    mtrl_nm_nm: Optional[str] = None

    sl_rlse_no: Optional[str] = None
    ord_no: Optional[str] = None
    ord_seq: Optional[int] = None

    sl_co_cd: Optional[str] = None
    sl_co_nm: Optional[str] = None

    itm_qty: Optional[float] = None
    uom_nm: Optional[str] = None


class PerProdListResponse(BaseModel):
    items: List[PerProdListItem]
    count: int
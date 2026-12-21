from __future__ import annotations

from typing import List, Optional
from pydantic import BaseModel


class ProdPlnListItem(BaseModel):
    lot_div_no: Optional[str] = None
    lot_div_seq: Optional[int] = None

    prod_pln_dt: Optional[str] = None
    make_st_dt: Optional[str] = None

    eq_nm: Optional[str] = None
    lot_div_qty: Optional[float] = None
    mm_rmk: Optional[str] = None

    itm_nm: Optional[str] = None
    itm_cd: Optional[str] = None
    itm_sz_nm: Optional[str] = None

    n1st_itm_grp_nm: Optional[str] = None
    mtrl_nm_nm: Optional[str] = None

    chnl_cd: Optional[str] = None

    wrk_expt_dt: Optional[str] = None
    wrk_man_cd: Optional[str] = None
    usr_n1st_nm: Optional[str] = None

    uom_nm: Optional[str] = None
    itm_qty: Optional[float] = None


class ProdPlnListResponse(BaseModel):
    items: List[ProdPlnListItem]
    count: int
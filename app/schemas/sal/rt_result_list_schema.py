from __future__ import annotations

from typing import Optional, List
from pydantic import BaseModel


class RtResultListItem(BaseModel):
    rn: Optional[int] = None

    sl_bil_rtn_no: Optional[str] = None
    sl_bil_rtn_dt: Optional[str] = None  # "YYYY-MM-DD"

    sl_co_cd: Optional[str] = None
    co_nm: Optional[str] = None
    sl_itm_rmk: Optional[str] = None

    sl_bil_rtn_seq: Optional[int] = None
    sl_bil_no: Optional[str] = None
    sl_bil_seq: Optional[int] = None

    sl_rtn_cd: Optional[str] = None
    sl_rtn_nm: Optional[str] = None

    sl_bad_itm_cd: Optional[str] = None
    sl_bad_itm_nm: Optional[str] = None

    itm_cd: Optional[str] = None
    itm_nm: Optional[str] = None
    itm_sz_nm: Optional[str] = None
    uom_nm: Optional[str] = None

    sl_rtn_itm_qty: Optional[float] = None
    md_qty: Optional[float] = None

    sl_rtn_itm_rmk: Optional[str] = None

    sl_rtn_itm_amt: Optional[float] = None
    sl_rtn_itm_tax_amt: Optional[float] = None

    sl_bil_dt: Optional[str] = None      # "YYYY-MM-DD"
    itm_loc_nm: Optional[str] = None

    sl_itm_prc_val: Optional[float] = None
    sl_itm_dc_rte: Optional[float] = None
    sl_itm_prc_dc_val: Optional[float] = None
    sl_itm_amt: Optional[float] = None

    sl_bil_dt_nm: Optional[str] = None   # "YYYY-MM-DD HH:MM:SS.mmm"
    chnl_cd: Optional[str] = None


class RtResultListResponse(BaseModel):
    items: List[RtResultListItem]
    count: int
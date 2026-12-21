from __future__ import annotations

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel


class ProdBadListItem(BaseModel):
    chnl_cd: Optional[str] = None
    proc_lot_no: Optional[str] = None
    proc_bad_cd: Optional[str] = None
    proc_bad_nm: Optional[str] = None
    itm_qty: Optional[float] = None
    itm_bad_rmk: Optional[str] = None
    cre_usr_id: Optional[str] = None
    cre_dt: Optional[datetime] = None
    upd_usr_id: Optional[str] = None
    upd_dt: Optional[datetime] = None


class ProdBadListResponse(BaseModel):
    items: List[ProdBadListItem]
    count: int

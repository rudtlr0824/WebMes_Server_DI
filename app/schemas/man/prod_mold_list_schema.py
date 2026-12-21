from __future__ import annotations

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel


class ProdMoldListItem(BaseModel):
    chnl_cd: Optional[str] = None
    proc_lot_no: Optional[str] = None
    mold_insp_cd: Optional[str] = None
    mold_insp_nm: Optional[str] = None
    insp_qty: Optional[float] = None
    mold_insp_rmk: Optional[str] = None
    cre_usr_id: Optional[str] = None
    cre_dt: Optional[datetime] = None
    upd_usr_id: Optional[str] = None
    upd_dt: Optional[datetime] = None


class ProdMoldListResponse(BaseModel):
    items: List[ProdMoldListItem]
    count: int

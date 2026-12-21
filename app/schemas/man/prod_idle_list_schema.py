from __future__ import annotations

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel


class ProdIdleListItem(BaseModel):
    chnl_cd: Optional[str] = None
    proc_lot_no: Optional[str] = None
    idle_bad_cd: Optional[str] = None
    idle_bad_nm: Optional[str] = None
    idle_mnts: Optional[float] = None
    idle_rmk: Optional[str] = None
    cre_usr_id: Optional[str] = None
    cre_dt: Optional[datetime] = None
    upd_usr_id: Optional[str] = None
    upd_dt: Optional[datetime] = None


class ProdIdleListResponse(BaseModel):
    items: List[ProdIdleListItem]
    count: int

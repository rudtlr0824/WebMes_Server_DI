from __future__ import annotations

from typing import List, Optional
from pydantic import BaseModel


class ItmRoutListItem(BaseModel):
    rn: Optional[int] = None
    chnl_cd: Optional[str] = None
    itm_cd: Optional[str] = None
    itm_nm: Optional[str] = None

    rout_cd: Optional[str] = None
    rout_nm: Optional[str] = None
    rout_seq: Optional[int] = None

    prod_clss_cd: Optional[str] = None
    prod_clss_nm: Optional[str] = None
    loc_cd: Optional[str] = None

    upd_usr_id: Optional[str] = None


class ItmRoutListResponse(BaseModel):
    items: List[ItmRoutListItem]
    count: int
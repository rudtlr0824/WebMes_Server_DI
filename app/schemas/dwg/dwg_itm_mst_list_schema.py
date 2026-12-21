from __future__ import annotations

from typing import List, Optional
from pydantic import BaseModel


class ManItmMstListItem(BaseModel):
    rn: Optional[int] = None
    itm_cd: Optional[str] = None
    itm_nm: Optional[str] = None
    itm_sz_nm: Optional[str] = None
    gbn: Optional[str] = None
    n1st_itm_grp_cd: Optional[str] = None
    n1st_itm_grp_nm: Optional[str] = None
    dwg_nm: Optional[str] = None
    dwg_file_nm: Optional[str] = None
    dwg_rmk: Optional[str] = None


class ManItmMstListResponse(BaseModel):
    items: List[ManItmMstListItem]
    count: int

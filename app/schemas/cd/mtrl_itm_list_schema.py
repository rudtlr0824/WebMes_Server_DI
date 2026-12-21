from __future__ import annotations

from typing import List, Optional
from pydantic import BaseModel


class MtrlItmListItem(BaseModel):
    rn: Optional[int] = None
    chnl_cd: Optional[str] = None
    itm_cd: Optional[str] = None

    mtrl_itm_seq: Optional[int] = None
    mtrl_itm_cd: Optional[str] = None

    mtrl_itm_nm: Optional[str] = None
    itm_sz_nm: Optional[str] = None

    use_qty: Optional[float] = None
    rout_cd: Optional[str] = None

    cre_usr_id: Optional[str] = None
    upd_usr_id: Optional[str] = None


class MtrlItmListResponse(BaseModel):
    items: List[MtrlItmListItem]
    count: int
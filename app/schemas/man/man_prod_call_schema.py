from __future__ import annotations

from typing import List, Optional
from pydantic import BaseModel


class ManProdCallItem(BaseModel):
    lot_div_no: Optional[str] = None
    prod_ord_no: Optional[str] = None
    prod_pln_dt: Optional[str] = None

    itm_cd: Optional[str] = None
    itm_nm: Optional[str] = None
    itm_sz_nm: Optional[str] = None

    lot_div_qty: Optional[float] = None


class ManProdCallResponse(BaseModel):
    items: List[ManProdCallItem]
    count: int

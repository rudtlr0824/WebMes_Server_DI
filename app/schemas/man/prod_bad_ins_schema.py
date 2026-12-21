from __future__ import annotations

from typing import Optional
from pydantic import BaseModel, Field


class ProdBadInsRequest(BaseModel):
    proc_lot_no: str = Field(..., description="공정 LOT 번호")
    proc_bad_cd: str = Field(..., description="불량코드")
    itm_qty: float = Field(..., description="불량수량")
    itm_bad_rmk: Optional[str] = Field(None, description="불량비고")


class ProdBadInsResponse(BaseModel):
    rtn_cd: str
    rtn_msg: str

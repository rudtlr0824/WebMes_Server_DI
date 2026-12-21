from __future__ import annotations

from typing import Optional
from pydantic import BaseModel, Field


class ProdPlnDelRequest(BaseModel):
    lot_div_no: str = Field(..., description="LOT 분할 번호")
    lot_div_seq: int = Field(..., description="LOT 분할 순번")


class ProdPlnDelResponse(BaseModel):
    rtn_cd: str
    rtn_msg: str
    lot_div_no: Optional[str] = None
    lot_div_seq: Optional[int] = None
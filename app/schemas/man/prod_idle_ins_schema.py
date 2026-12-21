from __future__ import annotations

from typing import Optional
from pydantic import BaseModel, Field


class ProdIdleInsRequest(BaseModel):
    proc_lot_no: str = Field(..., description="공정 LOT 번호")
    idle_bad_cd: str = Field(..., description="비가동코드")
    idle_mnts: float = Field(..., description="비가동시간(분)")
    idle_rmk: Optional[str] = Field(None, description="비가동비고")


class ProdIdleInsResponse(BaseModel):
    rtn_cd: str
    rtn_msg: str

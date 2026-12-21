from __future__ import annotations

from typing import Optional
from pydantic import BaseModel, Field


class ProdMoldInsRequest(BaseModel):
    proc_lot_no: str = Field(..., description="공정 LOT 번호")
    mold_insp_cd: str = Field(..., description="금형점검코드")
    insp_qty: float = Field(..., description="점검수량")
    mold_insp_rmk: Optional[str] = Field(None, description="금형점검비고")


class ProdMoldInsResponse(BaseModel):
    rtn_cd: str
    rtn_msg: str

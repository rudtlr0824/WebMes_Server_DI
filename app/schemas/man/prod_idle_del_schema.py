from __future__ import annotations

from pydantic import BaseModel, Field


class ProdIdleDelRequest(BaseModel):
    proc_lot_no: str = Field(..., description="공정 LOT 번호")
    idle_bad_cd: str = Field(..., description="비가동코드")


class ProdIdleDelResponse(BaseModel):
    rtn_cd: str
    rtn_msg: str

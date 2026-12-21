from __future__ import annotations

from pydantic import BaseModel, Field


class ProdBadDelRequest(BaseModel):
    proc_lot_no: str = Field(..., description="공정 LOT 번호")
    proc_bad_cd: str = Field(..., description="불량코드")


class ProdBadDelResponse(BaseModel):
    rtn_cd: str
    rtn_msg: str

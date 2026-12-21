from __future__ import annotations

from pydantic import BaseModel, Field


class ProdMoldDelRequest(BaseModel):
    proc_lot_no: str = Field(..., description="공정 LOT 번호")
    mold_insp_cd: str = Field(..., description="금형점검코드")


class ProdMoldDelResponse(BaseModel):
    rtn_cd: str
    rtn_msg: str

from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class DwgEqDwgDelRequest(BaseModel):
    prod_eq_no: str = Field(..., description="설비번호")
    itm_eq_seq: int = Field(..., description="설비도면 이력 순번")


class DwgEqDwgDelResponse(BaseModel):
    rtn_cd: str
    rtn_msg: str
    prod_eq_no: Optional[str] = None
    itm_eq_seq: Optional[int] = None

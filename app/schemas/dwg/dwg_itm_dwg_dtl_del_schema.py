from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class ManItmDwgDtlDelRequest(BaseModel):
    itm_cd: str = Field(..., description="품목코드")
    itm_dwg_seq: int = Field(..., description="도면 순번")


class ManItmDwgDtlDelResponse(BaseModel):
    rtn_cd: str
    rtn_msg: str
    itm_cd: Optional[str] = None
    itm_dwg_seq: Optional[int] = None

from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class DwgMoldDwgDelRequest(BaseModel):
    mold_no: str = Field(..., description="금형코드")
    itm_mold_seq: int = Field(..., description="금형도면 이력 순번")


class DwgMoldDwgDelResponse(BaseModel):
    rtn_cd: str
    rtn_msg: str
    mold_cd: Optional[str] = None
    itm_mold_seq: Optional[int] = None

from __future__ import annotations

from typing import Optional
from pydantic import BaseModel, Field


class MtrlItmDelRequest(BaseModel):
    itm_cd: str = Field(..., description="품목코드")
    mtrl_itm_cd: str = Field(..., description="자재품목코드")
    mtrl_itm_seq: int = Field(..., description="자재순번")


class MtrlItmDelResponse(BaseModel):
    rtn_cd: str
    rtn_msg: str
    itm_cd: Optional[str] = None
    mtrl_itm_cd: Optional[str] = None
    mtrl_itm_seq: Optional[int] = None
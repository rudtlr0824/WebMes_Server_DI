from __future__ import annotations

from typing import Optional
from pydantic import BaseModel, Field


class MtrlItmInsRequest(BaseModel):
    itm_cd: str = Field(..., description="품목코드")
    mtrl_itm_cd: str = Field(..., description="자재품목코드")
    use_qty: float = Field(..., description="소요량")
    rout_cd: str = Field(..., description="공정코드")


class MtrlItmInsResponse(BaseModel):
    rtn_cd: str
    rtn_msg: str
    itm_cd: Optional[str] = None
    mtrl_itm_cd: Optional[str] = None
    mtrl_itm_seq: Optional[int] = None
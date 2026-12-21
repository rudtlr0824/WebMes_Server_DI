from __future__ import annotations

from typing import Optional
from pydantic import BaseModel, Field


class ItmRoutInsRequest(BaseModel):
    itm_cd: str = Field(..., description="품목코드")
    rout_cd: str = Field(..., description="공정코드")
    prod_clss_cd: str = Field(..., description="생산구분코드")


class ItmRoutInsResponse(BaseModel):
    rtn_cd: str
    rtn_msg: str
    itm_cd: Optional[str] = None
    rout_cd: Optional[str] = None
    rout_seq: Optional[int] = None
    rout_itm_cd: Optional[str] = None
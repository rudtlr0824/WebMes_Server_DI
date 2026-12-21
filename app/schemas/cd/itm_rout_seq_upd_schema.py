from __future__ import annotations

from typing import Optional
from pydantic import BaseModel, Field


class ItmRoutSeqUpdRequest(BaseModel):
    itm_cd: str = Field(..., description="품목코드")
    rout_cd: str = Field(..., description="공정코드")
    rout_seq: int = Field(..., description="변경할 공정순번")


class ItmRoutSeqUpdResponse(BaseModel):
    rtn_cd: str
    rtn_msg: str
    itm_cd: Optional[str] = None
    rout_cd: Optional[str] = None
    rout_seq: Optional[int] = None
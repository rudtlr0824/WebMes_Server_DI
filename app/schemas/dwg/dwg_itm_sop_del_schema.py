from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class DwgItmSopDelRequest(BaseModel):
    itm_cd: str = Field(..., description="품목코드")
    itm_wrk_doc_seq: int = Field(..., description="작업표준서 순번")


class DwgItmSopDelResponse(BaseModel):
    rtn_cd: str
    rtn_msg: str
    itm_cd: Optional[str] = None
    itm_wrk_doc_seq: Optional[int] = None

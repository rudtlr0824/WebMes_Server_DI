from __future__ import annotations

from datetime import date
from pydantic import BaseModel, Field


class SlDtlUpdRequest(BaseModel):
    sl_itm_cd: str = Field(..., max_length=50)
    sl_itm_qty: float
    sl_itm_prc_val: float
    sl_itm_amt: int
    sl_itm_rmk: str | None = Field(None, max_length=200)
    in_req_dt: date | None = None  # NULL 허용이면 None OK


class SlDtlUpdResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
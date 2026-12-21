from __future__ import annotations

from pydantic import BaseModel


class SlDtlDelResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
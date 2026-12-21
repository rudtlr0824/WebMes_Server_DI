from __future__ import annotations

from pydantic import BaseModel


class SlMstDelResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
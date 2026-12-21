from __future__ import annotations

from datetime import date
from typing import Optional

from pydantic import BaseModel, Field


class SlMstUpdRequest(BaseModel):

    sl_rlse_dt: date
    sl_co_cd: str = Field(..., max_length=30)
    sl_area_cd: str = Field(..., max_length=10)

    sl_trsp_cd: Optional[str] = Field(None, max_length=30)
    sl_trsp_veh_cd: Optional[str] = Field(None, max_length=30)

    sl_rmk: Optional[str] = None
    due_dt: Optional[date] = None

    sl_doc_file_nm: Optional[str] = Field(None, max_length=200)
    sl_doc_file: Optional[bytes] = None

    sl_ctrt_nm: Optional[str] = Field(None, max_length=200)
    sl_pur_nm: Optional[str] = Field(None, max_length=200)

    sl_n1st_cd: Optional[str] = Field(None, max_length=30)
    sl_n2nd_cd: Optional[str] = Field(None, max_length=30)
    sl_clss_cd: Optional[str] = Field(None, max_length=30)

    due_fx_dt: Optional[date] = None


class SlMstUpdResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
from __future__ import annotations

from datetime import date
from typing import Optional

from pydantic import BaseModel, Field


class SlMstInsReq(BaseModel):
    sl_area_cd: str = Field(..., max_length=10)

    sl_rlse_dt: date
    sl_co_cd: str = Field(..., max_length=30)

    sl_trsp_cd: Optional[str] = Field(None, max_length=30)
    sl_trsp_veh_cd: Optional[str] = Field(None, max_length=30)
    sl_rmk: Optional[str] = None

    due_dt: Optional[date] = None
    sl_doc_file_nm: Optional[str] = Field(None, max_length=200)
    # 파일은 나중에 multipart로 바꾸는 걸 권장. 일단 bytes로 받으면 base64로 들어옴.
    sl_doc_file: Optional[bytes] = None

    sl_ctrt_nm: Optional[str] = Field(None, max_length=200)
    sl_pur_nm: Optional[str] = Field(None, max_length=200)

    sl_n1st_cd: Optional[str] = Field(None, max_length=30)
    sl_n2nd_cd: Optional[str] = Field(None, max_length=30)
    sl_clss_cd: Optional[str] = Field(None, max_length=30)

    due_fx_dt: Optional[date] = None


class SlMstInsRes(BaseModel):
    rtn_cd: str
    rtn_msg: str
    sl_rlse_no: Optional[str] = None
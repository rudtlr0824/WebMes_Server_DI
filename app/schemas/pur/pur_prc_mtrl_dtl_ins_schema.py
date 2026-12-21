# app/schemas/pur/pur_prc_mtrl_dtl_ins_schema.py
from __future__ import annotations

from datetime import date
from typing import Optional

from pydantic import BaseModel, Field


class PurPrcMtrlDtlInsReq(BaseModel):
    itm_cd: str = Field(..., max_length=30, description="품목코드")
    co_no: str = Field(..., max_length=20, description="거래처번호")

    cng_aply_dt: date = Field(..., description="단가적용일자")
    itm_bztp_flg: Optional[str] = Field(None, max_length=1, description="품목업태구분")

    co_ut_prc: Optional[float] = Field(None, description="매입단가")

    mn_co_flg: Optional[str] = Field(None, max_length=1, description="주거래처여부(Y/N)")
    crnt_prc_flg: Optional[str] = Field(None, max_length=1, description="현재단가여부(Y/N)")

    uom_cd: Optional[str] = Field(None, max_length=10, description="단위코드")
    lot_val: Optional[float] = Field(None, description="LOT수량")
    curr_cd: Optional[str] = Field(None, max_length=10, description="통화코드")
    cng_his_desc: Optional[str] = Field(None, max_length=500, description="변경이력설명")


class PurPrcMtrlDtlInsRes(BaseModel):
    rtn_cd: str
    rtn_msg: str

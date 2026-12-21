# app/schemas/pur/pur_clz_close_cancel_schema.py
from __future__ import annotations

from datetime import date

from pydantic import BaseModel, Field


class PurClzCloseCancelReq(BaseModel):
    pur_clz_yrmon: str = Field(..., pattern=r"^\d{6}$", description="정산년월(YYYYMM)")
    co_no: str = Field(..., max_length=20, description="거래처번호(매입처코드)")
    area_cd: str = Field(..., max_length=10, description="지역코드")
    itm_cd: str = Field(..., max_length=30, description="품목코드")
    sl_adj_cd: str = Field(..., max_length=10, description="정산조정코드")
    inaud_dt: date = Field(..., description="입출고검수일자")


class PurClzCloseCancelRes(BaseModel):
    rtn_cd: str
    rtn_msg: str

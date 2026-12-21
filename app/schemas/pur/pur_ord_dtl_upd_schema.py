# app/schemas/pur/pur_ord_dtl_upd_schema.py
from __future__ import annotations

from datetime import date
from typing import Optional

from pydantic import BaseModel, Field


class PurOrdDtlUpdReq(BaseModel):
    itm_cd: str = Field(..., max_length=30, description="품목코드")

    co_ut_prc: Optional[float] = Field(None, description="매입단가")
    pur_qty: Optional[float] = Field(None, description="발주수량")
    pur_amt: Optional[float] = Field(None, description="발주금액")

    pur_itm_rmk: Optional[str] = Field(None, description="품목비고")
    due_dt: Optional[date] = Field(None, description="납기일")


class PurOrdDtlUpdRes(BaseModel):
    rtn_cd: str
    rtn_msg: str

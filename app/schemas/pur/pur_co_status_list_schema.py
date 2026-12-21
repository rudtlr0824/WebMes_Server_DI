# app/schemas/pur/pur_co_status_list_schema.py
from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class PurCoStatusListReq(BaseModel):
    fm_dt: str = Field(..., pattern=r"^\d{6}$", description="조회 시작년월(YYYYMM)")
    to_dt: str = Field(..., pattern=r"^\d{6}$", description="조회 종료년월(YYYYMM)")


class PurCoStatusListItem(BaseModel):
    co_no: Optional[str] = Field(None, description="거래처번호(매입처코드)")
    co_nm: Optional[str] = Field(None, description="거래처명(매입처명)")

    itm_cd: Optional[str] = Field(None, description="품목코드")
    itm_nm: Optional[str] = Field(None, description="품목명")
    itm_sz_nm: Optional[str] = Field(None, description="품목규격명")

    inaud_dt: Optional[str] = Field(None, description="입고검수일자")
    inaud_qty: Optional[float] = Field(None, description="입고검수수량")
    inaud_prc: Optional[float] = Field(None, description="입고검수단가")
    inaud_amt: Optional[float] = Field(None, description="입고검수금액")


class PurCoStatusListRes(BaseModel):
    items: list[PurCoStatusListItem] = []

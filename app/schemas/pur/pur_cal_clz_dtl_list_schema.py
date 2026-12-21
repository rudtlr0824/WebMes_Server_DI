# app/schemas/pur/pur_cal_clz_dtl_list_schema.py
from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class PurCalClzDtlListReq(BaseModel):
    co_cd: str = Field(..., max_length=20, description="거래처코드")
    fm_dt: str = Field(..., pattern=r"^\d{6}$", description="정산년월(YYYYMM)")
    clz_flg: str = Field(..., pattern=r"^[YN]$", description="마감여부(N: 미마감, Y: 마감)")


class PurCalClzDtlListItem(BaseModel):
    insrl_no: Optional[str] = Field(None, description="입고검수번호")
    insrl_seq: Optional[int] = Field(None, description="입고검수순번")
    itm_cd: Optional[str] = Field(None, description="품목코드")
    itm_nm: Optional[str] = Field(None, description="품목명")
    itm_sz_nm: Optional[str] = Field(None, description="품목규격명")
    inaud_amt: Optional[float] = Field(None, description="입고검수금액")
    inaud_rmk: Optional[str] = Field(None, description="검수비고")
    clz_flg: Optional[str] = Field(None, description="마감여부")
    clz_dt: Optional[str] = Field(None, description="마감일자")


class PurCalClzDtlListRes(BaseModel):
    items: list[PurCalClzDtlListItem] = []

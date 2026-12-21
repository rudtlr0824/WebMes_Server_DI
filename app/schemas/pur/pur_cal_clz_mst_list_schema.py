# app/schemas/pur/pur_cal_clz_mst_list_schema.py
from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class PurCalClzMstListReq(BaseModel):
    fm_dt: str = Field(..., pattern=r"^\d{6}$", description="정산년월(YYYYMM)")

    co_cd: Optional[str] = Field(None, max_length=20, description="거래처코드(선택)")
    clz_flg: str = Field(..., pattern=r"^[YN]$", description="마감자료 조회 여부")


class PurCalClzMstListItem(BaseModel):
    co_cd: Optional[str] = Field(None, description="거래처코드")
    co_nm: Optional[str] = Field(None, description="거래처명")
    bef_amt: Optional[float] = Field(None, description="전월 금액")
    curr_amt: Optional[float] = Field(None, description="당월 금액")


class PurCalClzMstListRes(BaseModel):
    items: list[PurCalClzMstListItem] = []

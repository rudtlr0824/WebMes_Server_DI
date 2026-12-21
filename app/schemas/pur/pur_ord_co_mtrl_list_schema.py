# app/schemas/pur/pur_ord_co_mtrl_list_schema.py
from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class PurOrdCoMtrlItem(BaseModel):
    co_no: Optional[str] = Field(None, description="거래처번호(매입처코드)")
    co_nm: Optional[str] = Field(None, description="거래처명(매입처명)")
    chnl_cd: Optional[str] = Field(None, description="채널코드")
    sl_rlse_no: Optional[str] = Field(None, description="수주(출고)번호")


class PurOrdCoMtrlRes(BaseModel):
    items: list[PurOrdCoMtrlItem] = []

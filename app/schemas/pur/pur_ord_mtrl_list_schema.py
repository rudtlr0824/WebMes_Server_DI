# app/schemas/pur/pur_ord_mtrl_list_schema.py
from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class PurOrdMtrlItem(BaseModel):
    itm_cd: Optional[str] = Field(None, description="품목코드")
    itm_nm: Optional[str] = Field(None, description="품목명")
    itm_sz_nm: Optional[str] = Field(None, description="품목규격명")
    n1st_itm_grp_nm: Optional[str] = Field(None, description="품목 1차 그룹명")
    mtrl_nm_nm: Optional[str] = Field(None, description="차종명")

    co_ut_prc: Optional[float] = Field(None, description="매입단가")

    req_qty: Optional[float] = Field(None, description="소요수량")
    rel_qty: Optional[float] = Field(None, description="출고(발주)수량")
    rep_qty: Optional[float] = Field(None, description="대체수량")
    inp_qty: Optional[float] = Field(None, description="투입(발주필요)수량")


class PurOrdMtrlRes(BaseModel):
    items: list[PurOrdMtrlItem] = []

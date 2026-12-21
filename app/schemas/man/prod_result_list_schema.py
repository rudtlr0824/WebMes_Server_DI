from __future__ import annotations

from typing import List, Optional
from pydantic import BaseModel, Field


class ProdResultListItem(BaseModel):
    rn: Optional[int] = Field(None, description="순번")
    make_end_dt: Optional[str] = Field(None, description="생산 완료일")
    lot_div_no: Optional[str] = Field(None, description="LOT 분할번호")
    prgs_nm: Optional[str] = Field(None, description="진행상태명")

    itm_cd: Optional[str] = Field(None, description="품목코드")
    itm_nm: Optional[str] = Field(None, description="품목명")
    itm_sz_nm: Optional[str] = Field(None, description="품목규격명")

    prod_qty: Optional[float] = Field(None, description="생산수량")
    mm_rmk: Optional[str] = Field(None, description="생산지시 비고")
    lot_div_qty: Optional[float] = Field(None, description="LOT 분할수량")

    n1st_itm_grp_nm: Optional[str] = Field(None, description="1차 품목그룹명")
    mtrl_nm_nm: Optional[str] = Field(None, description="재질명")

    sl_rlse_no: Optional[str] = Field(None, description="출고번호")
    sl_co_cd: Optional[str] = Field(None, description="판매 거래처코드")
    sl_co_nm: Optional[str] = Field(None, description="판매 거래처명")

    uom_nm: Optional[str] = Field(None, description="단위명")
    jb_rmk: Optional[str] = Field(None, description="작업 비고")
    sl_itm_rmk: Optional[str] = Field(None, description="출고 품목 비고")


class ProdResultListResponse(BaseModel):
    items: List[ProdResultListItem]
    count: int

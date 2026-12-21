from __future__ import annotations

from typing import Optional
from pydantic import BaseModel, Field


class ProdPlnInsRequest(BaseModel):
    area_cd: str = Field(..., description="사업장/창고/영역 코드")
    itm_cd: str = Field(..., description="품목코드")
    lot_div_qty: float = Field(..., description="지시수량")
    mm_rmk: Optional[str] = Field(None, description="비고")
    wrk_expt_dt: str = Field(..., description="작업예정일 YYYY-MM-DD")
    wrk_man_cd: str = Field(..., description="작업담당자")
    prod_pln_dt: str = Field(..., description="생산계획일 YYYY-MM-DD")


class ProdPlnInsResponse(BaseModel):
    rtn_cd: str
    rtn_msg: str
    lot_div_no: Optional[str] = None
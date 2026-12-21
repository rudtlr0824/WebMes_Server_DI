from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


class ProdPlnUpdRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    lot_div_no: str = Field(..., description="LOT 분할번호")
    lot_div_seq: int = Field(..., description="LOT 분할순번")
    itm_cd: str = Field(..., description="품목코드")
    lot_div_qty: float = Field(..., description="작업지시수량")
    mm_rmk: Optional[str] = Field(None, description="비고")
    make_end_dt: Optional[str] = Field(None, description="제조완료예정일 YYYY-MM-DD")
    prod_pln_dt: str = Field(..., description="생산계획일 YYYY-MM-DD")
    dy_ngt_flg: Optional[Literal["D", "N"]] = Field(
        None,
        alias="dyNgtFlg",
        description="주야간구분(D: 주간, N: 야간, 미입력 시 기존 값 유지)",
    )
    wrk_man_cd: str = Field(..., description="작업담당자")


class ProdPlnUpdResponse(BaseModel):
    rtn_cd: str
    rtn_msg: str
    lot_div_no: Optional[str] = None
    lot_div_seq: Optional[int] = None

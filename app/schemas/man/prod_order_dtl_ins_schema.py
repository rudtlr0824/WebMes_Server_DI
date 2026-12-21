from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


class ProdOrderDtlInsRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    sl_rlse_no: str = Field(..., description="수주번호")
    sl_rlse_seq: int = Field(..., description="수주순번")
    itm_cd: str = Field(..., description="품목코드")
    lot_div_qty: float = Field(..., description="작업지시수량")
    mm_rmk: Optional[str] = Field(None, description="비고")
    make_end_dt: str = Field(..., description="제조완료예정일 YYYY-MM-DD")
    wrk_man_cd: str = Field(..., description="작업담당자")
    prod_pln_dt: str = Field(..., description="생산계획일 YYYY-MM-DD")
    dy_ngt_flg: Optional[Literal["D", "N"]] = Field(
        "D",
        alias="dyNgtFlg",
        description="주야간구분(D: 주간, N: 야간, 미입력 시 D)",
    )


class ProdOrderDtlInsResponse(BaseModel):
    rtn_cd: str
    rtn_msg: str
    lot_div_no: Optional[str] = None
    sl_rlse_seq: Optional[int] = None

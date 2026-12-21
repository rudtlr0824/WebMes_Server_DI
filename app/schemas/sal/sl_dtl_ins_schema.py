# app/schemas/sal/sl_dtl_ins_schema.py
from __future__ import annotations

from datetime import date
from decimal import Decimal
from pydantic import BaseModel, Field


class SlDtlInsRequest(BaseModel):
    sl_rlse_no: str = Field(..., max_length=50)
    sl_rlse_seq: int | None = Field(
        default=None,
        description="하위 호환용 입력값이며, 신규 등록 순번은 서버에서 자동 생성됩니다.",
    )
    sl_itm_cd: str = Field(..., max_length=50)
    in_req_dt: date
    hs_ord_no: str | None = Field(default=None, max_length=50)
    sl_itm_prc_val: Decimal | None = None
    sl_itm_qty: Decimal | None = None
    sl_itm_rmk: str | None = Field(default=None, max_length=200)


class SlDtlInsData(BaseModel):
    slRlseSeq: int


class SlDtlInsResponse(BaseModel):
    rtnCd: str
    rtnMsg: str
    data: SlDtlInsData | None = None

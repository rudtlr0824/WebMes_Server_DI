# app/schemas/pur/mtrl_mrp_calc_schema.py
from __future__ import annotations

from pydantic import BaseModel, Field


class MtrlMrpCalcReq(BaseModel):
    gitnbr: str = Field(..., max_length=30, description="품목코드(BOM 최상위 조립품)")
    gnqty: float = Field(..., description="수량(BOM 전개 배수)")
    order_no: str = Field(..., max_length=30, description="수주(출고)번호")
    order_seq: int = Field(..., description="수주(출고)순번")


class MtrlMrpCalcRes(BaseModel):
    rtn_cd: str
    rtn_msg: str

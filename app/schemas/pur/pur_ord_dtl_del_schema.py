# app/schemas/pur/pur_ord_dtl_del_schema.py
from __future__ import annotations

from pydantic import BaseModel


class PurOrdDtlDelRes(BaseModel):
    rtn_cd: str
    rtn_msg: str

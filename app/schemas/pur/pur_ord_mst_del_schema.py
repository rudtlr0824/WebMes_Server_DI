# app/schemas/pur/pur_ord_mst_del_schema.py
from __future__ import annotations

from pydantic import BaseModel


class PurOrdMstDelRes(BaseModel):
    rtn_cd: str
    rtn_msg: str

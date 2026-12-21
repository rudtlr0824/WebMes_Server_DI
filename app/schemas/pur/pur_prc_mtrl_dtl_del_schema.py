# app/schemas/pur/pur_prc_mtrl_dtl_del_schema.py
from __future__ import annotations

from pydantic import BaseModel


class PurPrcMtrlDtlDelRes(BaseModel):
    rtn_cd: str
    rtn_msg: str

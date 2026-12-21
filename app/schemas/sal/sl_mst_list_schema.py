# app/schemas/sal/sl_mst_list_schema.py
from __future__ import annotations

from datetime import date
from decimal import Decimal
from pydantic import BaseModel, Field


class SlMstListReq(BaseModel):
    fm_dt: date
    to_dt: date
    area_cd: str = Field(..., max_length=10)


class SlMstListItem(BaseModel):
    sl_co_cd: str | None = None
    sl_co_nm: str | None = None
    sl_rlse_nm: str | None = None
    sl_rlse_no: str | None = None
    sl_rlse_dt: str | None = None
    due_dt: str | None = None
    tot_amt: Decimal = Decimal("0.000")

    sl_area_cd: str | None = None
    sl_area_nm: str | None = None

    hdqtr_addr: str | None = None
    hdqtr_phn_no: str | None = None
    hdqtr_fax_no: str | None = None

    sl_rmk: str | None = None
    clz_flg: str | None = None

    cre_dt: str | None = None
    cre_us_id: str | None = None
    upd_dt: str | None = None
    upd_us_id: str | None = None

    chnl_cd: str | None = None


class SlMstListRes(BaseModel):
    items: list[SlMstListItem] = []

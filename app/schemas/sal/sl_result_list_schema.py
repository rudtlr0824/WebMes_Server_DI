from __future__ import annotations

from datetime import date
from pydantic import BaseModel, Field


class SlResultListReq(BaseModel):
    fm_dt: date
    to_dt: date
    area_cd: str = Field(..., max_length=10)


class SlResultListItem(BaseModel):
    sl_rlse_no: str | None = None
    uom_nm: str | None = None
    sl_rlse_dt: str | None = None
    due_dt: str | None = None
    due_fx_dt: str | None = None

    sl_co_cd: str | None = None
    co_nm: str | None = None

    sl_n1st_cd: str | None = None
    sl_n1st_nm: str | None = None
    sl_n2nd_cd: str | None = None
    sl_n2nd_nm: str | None = None

    itm_cd: str | None = None
    itm_nm: str | None = None
    itm_sz_nm: str | None = None

    sl_itm_qty: float | None = None
    sl_itm_prc_dc_rt: float | None = None
    itm_prc: float | None = None

    sl_itm_amt: float | None = None
    sl_itm_tax_amt: float | None = None
    sl_itm_rmk: str | None = None
    sum_amt: float | None = None

    sl_itm_prc_val: float | None = None
    n1st_itm_grp_nm: str | None = None
    mtrl_nm_nm: str | None = None


class SlResultListRes(BaseModel):
    items: list[SlResultListItem] = []
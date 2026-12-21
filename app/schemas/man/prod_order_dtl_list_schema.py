from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class ProdOrderDtlListItem(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    rn: Optional[int] = None

    lot_div_no: Optional[str] = None
    lot_div_seq: Optional[int] = None

    prod_pln_dt: Optional[str] = None
    make_end_dt: Optional[str] = None

    itm_nm: Optional[str] = None
    itm_cd: Optional[str] = None
    itm_sz_nm: Optional[str] = None

    wrk_man_cd: Optional[str] = None

    dy_ngt_nm: Optional[str] = Field(None, alias="dyNgtNm")
    dy_ngt_flg: Optional[str] = Field(None, alias="dyNgtFlg")

    lot_div_qty: Optional[float] = None
    mm_rmk: Optional[str] = None


class ProdOrderDtlListResponse(BaseModel):
    items: List[ProdOrderDtlListItem]
    count: int

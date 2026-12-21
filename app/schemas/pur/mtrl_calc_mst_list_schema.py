# app/schemas/pur/mtrl_calc_mst_list_schema.py
from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class MtrlCalcMstListItem(BaseModel):
    sl_rlse_no: Optional[str] = Field(None, description="수주(출고)번호")
    sl_rlse_seq: Optional[int] = Field(None, description="수주(출고)순번")

    co_nm: Optional[str] = Field(None, description="거래처명")

    sl_itm_cd: Optional[str] = Field(None, description="품목코드")
    itm_nm: Optional[str] = Field(None, description="품목명")
    itm_sz_nm: Optional[str] = Field(None, description="품목규격명")
    n1st_itm_grp_nm: Optional[str] = Field(None, description="품목 1차 그룹명")
    mtrl_nm_nm: Optional[str] = Field(None, description="차종명")

    sl_itm_qty: Optional[float] = Field(None, description="수주수량")

    chnl_cd: Optional[str] = Field(None, description="채널코드")


class MtrlCalcMstListRes(BaseModel):
    items: list[MtrlCalcMstListItem] = []

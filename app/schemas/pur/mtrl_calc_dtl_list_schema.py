# app/schemas/pur/mtrl_calc_dtl_list_schema.py
from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class MtrlCalcDtlListReq(BaseModel):
    sl_rlse_no: str = Field(..., max_length=30, description="수주(출고)번호")
    a_sl_rlse_seq: Optional[List[int]] = Field(None, description="수주순번 목록(선택, 비우면 전체)")


class MtrlCalcDtlListItem(BaseModel):
    co_no: Optional[str] = Field(None, description="거래처번호")
    co_nm: Optional[str] = Field(None, description="거래처명")

    itm_cd: Optional[str] = Field(None, description="품목코드")
    itm_nm: Optional[str] = Field(None, description="품목명")
    itm_sz_nm: Optional[str] = Field(None, description="품목규격명")
    car_itm_nm: Optional[str] = Field(None, description="차종품목명")
    n1st_itm_grp_nm: Optional[str] = Field(None, description="품목 1차 그룹명")
    mtrl_nm_nm: Optional[str] = Field(None, description="차종명")

    co_ut_prc: Optional[float] = Field(None, description="매입단가")

    req_qty: Optional[float] = Field(None, description="소요수량")
    rel_qty: Optional[float] = Field(None, description="출고(발주)수량")
    rep_qty: Optional[float] = Field(None, description="대체수량")
    inp_qty: Optional[float] = Field(None, description="투입(발주필요)수량")


class MtrlCalcDtlListRes(BaseModel):
    items: list[MtrlCalcDtlListItem] = []

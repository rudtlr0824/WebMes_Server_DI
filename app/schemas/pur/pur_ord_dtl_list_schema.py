# app/schemas/pur/pur_ord_dtl_list_schema.py
from __future__ import annotations

from pydantic import BaseModel, Field


class PurOrdDtlItem(BaseModel):
    rn: int | None = Field(None, description="순번")

    itm_cd: str | None = Field(None, description="품목코드")
    itm_nm: str | None = Field(None, description="품목명")
    itm_sz_nm: str | None = Field(None, description="품목규격명")

    pur_qty: float | int | None = Field(None, description="발주수량")
    curr_cd: str | None = Field(None, description="통화코드")
    co_ut_prc: float | int | None = Field(None, description="매입단가")
    pur_amt: float | int | None = Field(None, description="발주금액")

    due_dt: str | None = Field(None, description="납기일")
    pur_itm_rmk: str | None = Field(None, description="품목비고")

    cre_usr_id: str | None = Field(None, description="등록자 ID")
    usr_n1st_nm: str | None = Field(None, description="등록자명")
    phn_no: str | None = Field(None, description="등록자 연락처")

    clz_flg: str | None = Field(None, description="마감여부")

    pur_ord_no: str | None = Field(None, description="발주번호")
    pur_ord_seq: int | None = Field(None, description="발주순번")
    chnl_cd: str | None = Field(None, description="채널코드")

    uom_nm: str | None = Field(None, description="단위명")
    n1st_itm_grp_cd: str | None = Field(None, description="품목 1차 그룹코드")


class PurOrdDtlRes(BaseModel):
    items: list[PurOrdDtlItem] = []

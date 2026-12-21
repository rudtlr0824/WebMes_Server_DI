# app/schemas/pur/pur_ord_result_list_schema.py
from __future__ import annotations

from datetime import date
from typing import Optional

from pydantic import BaseModel, Field


class PurOrdResultListReq(BaseModel):
    fm_dt: date
    to_dt: date

    area_cd: Optional[str] = Field(None, max_length=10, description="지역코드")
    pur_co_cd: Optional[str] = Field(None, max_length=20, description="매입처코드")
    pur_clz_flg: Optional[str] = Field(None, max_length=1, description="마감여부")


class PurOrdResultListItem(BaseModel):
    rn: Optional[int] = Field(None, description="순번")

    area_cd: Optional[str] = Field(None, description="지역코드")
    area_nm: Optional[str] = Field(None, description="지역명")

    pur_ord_no: Optional[str] = Field(None, description="발주번호(-순번 포함)")
    pur_ord_seq: Optional[int] = Field(None, description="발주순번")

    co_cd: Optional[str] = Field(None, description="매입처코드")
    co_nm: Optional[str] = Field(None, description="매입처명")

    pur_dt: Optional[str] = Field(None, description="발주일자")
    pur_due_dt: Optional[str] = Field(None, description="납기일")

    itm_cd: Optional[str] = Field(None, description="품목코드")
    itm_nm: Optional[str] = Field(None, description="품목명")
    itm_sz_nm: Optional[str] = Field(None, description="품목규격명")
    n1st_itm_grp_nm: Optional[str] = Field(None, description="품목 1차 그룹명")
    mtrl_nm_nm: Optional[str] = Field(None, description="차종명")

    uom_cd: Optional[str] = Field(None, description="단위코드")
    uom_nm: Optional[str] = Field(None, description="단위명")

    pur_qty: Optional[float] = Field(None, description="발주수량")
    pur_rmn_qty: Optional[float] = Field(None, description="발주잔량")

    co_ut_prc: Optional[float] = Field(None, description="매입단가")
    sply_amt: Optional[float] = Field(None, description="공급가액")
    vat_amt: Optional[float] = Field(None, description="부가세액")
    pur_amt: Optional[float] = Field(None, description="발주금액(공급가액+부가세)")

    curr_nm: Optional[str] = Field(None, description="통화명")
    pur_itm_rmk: Optional[str] = Field(None, description="품목비고")

    chnl_cd: Optional[str] = Field(None, description="채널코드")
    itm_grp_clss_nm: Optional[str] = Field(None, description="품목그룹분류명")

    pur_clz_flg: Optional[str] = Field(None, description="마감여부")
    is_checkd: Optional[int] = Field(None, description="마감여부 체크박스 표시용 (0/1)")

    pur_sl_rlse_no: Optional[str] = Field(None, description="판매출고번호(연계)")
    sl_co_nm: Optional[str] = Field(None, description="수주처명(연계)")


class PurOrdResultListRes(BaseModel):
    items: list[PurOrdResultListItem] = []

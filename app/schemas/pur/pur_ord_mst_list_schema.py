# app/schemas/pur/pur_ord_mst_list_schema.py
from __future__ import annotations

from datetime import date
from pydantic import BaseModel, ConfigDict, Field


class PurOrdMstListReq(BaseModel):
    fm_dt: date
    to_dt: date
    area_cd: str = Field(..., max_length=10)
    co_cd: str | None = Field(None, max_length=20)

class PurOrdMstListItem(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    chnl_cd: str | None = Field(None, description="채널코드")
    area_cd: str | None = Field(None, description="지역코드")
    co_cd: str | None = Field(None, description="매입처코드")

    pur_dt: str | None = Field(None, description="발주일자")
    pur_due_dt: str | None = Field(None, description="납기일")

    pur_co_cd: str | None = Field(None, description="매입처코드")
    co_nm: str | None = Field(None, description="매입처")
    hdqtr_phn_no: str | None = Field(None, description="매입처 연락처(전화)")
    hdqtr_fax_no: str | None = Field(None, description="매입처 팩스번호")

    pur_ord_no: str | None = Field(None, description="발주번호")

    upd_usr_id: str | None = Field(None, description="수정자 ID")
    upd_usr_nm: str | None = Field(None, description="수정자명")

    sl_rlse_no: str | None = Field(None, description="판매출고번호(연계)")
    sl_pj_cd: str | None = Field(None, description="영업 프로젝트코드")

    pur_rmk: str | None = Field(None, description="비고")
    pur_nm: str | None = Field(None, description="발주명")
    pur_ctrt_nm: str | None = Field(None, description="계약명")
    py_gv_cndtn: str | None = Field(None, description="지급조건")
    pur_n1st_cd: str | None = Field(None, description="발주 1차 코드")
    pur_n2nd_cd: str | None = Field(None, description="발주 2차 코드")
    pur_doc_file_nm: str | None = Field(None, description="첨부파일명")
    curr_cd: str = Field("KRW", alias="currCd", description="통화코드(NULL이면 KRW)")


class PurOrdMstListRes(BaseModel):
    items: list[PurOrdMstListItem] = []

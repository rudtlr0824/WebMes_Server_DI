# app/schemas/pur/pur_ord_mst_sub_schema.py
from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class PurOrdMstSubItem(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    chnl_cd: Optional[str] = Field(None, description="채널코드")
    pur_ord_no: Optional[str] = Field(None, description="발주번호")

    pur_co_cd: Optional[str] = Field(None, description="매입처코드")
    co_nm: Optional[str] = Field(None, description="매입처명")
    hdqtr_phn_no: Optional[str] = Field(None, description="매입처 연락처(전화)")

    area_cd: Optional[str] = Field(None, description="지역코드")
    area_nm: Optional[str] = Field(None, description="지역명")

    pur_dt: Optional[str] = Field(None, description="발주일자")
    pur_due_dt: Optional[str] = Field(None, description="납기일")

    pur_itm_cd: Optional[str] = Field(None, description="발주 품목코드")
    pur_itm_nm: Optional[str] = Field(None, description="발주 품목명")

    pur_clz_flg: Optional[str] = Field(None, description="마감여부")
    pur_rmk: Optional[str] = Field(None, description="비고")
    pur_nm: Optional[str] = Field(None, description="발주명")
    pur_ctrt_nm: Optional[str] = Field(None, description="계약명")
    py_gv_cndtn: Optional[str] = Field(None, description="지급조건")

    pur_n1st_cd: Optional[str] = Field(None, description="발주 1차 코드")
    pur_n1st_nm: Optional[str] = Field(None, description="발주 1차 코드명")
    pur_n2nd_cd: Optional[str] = Field(None, description="발주 2차 코드")
    pur_n2nd_nm: Optional[str] = Field(None, description="발주 2차 코드명")

    pur_doc_file_nm: Optional[str] = Field(None, description="첨부파일명")
    pur_doc_file: Optional[bytes] = Field(None, description="첨부파일")

    cre_usr_id: Optional[str] = Field(None, description="등록자 ID")
    cre_usr_nm: Optional[str] = Field(None, description="등록자명")
    cre_dt: Optional[str] = Field(None, description="등록일시")

    upd_usr_id: Optional[str] = Field(None, description="수정자 ID")
    upd_dt: Optional[str] = Field(None, description="최종 상세 라인 수정일시")
    curr_cd: str = Field("KRW", alias="currCd", description="통화코드(NULL이면 KRW)")


class PurOrdMstSubRes(BaseModel):
    item: Optional[PurOrdMstSubItem] = None

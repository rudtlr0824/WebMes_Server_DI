# app/schemas/pur/pur_ord_mst_upd_schema.py
from __future__ import annotations

from datetime import date
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class PurOrdMstUpdReq(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
        json_schema_extra={
            "example": {
                "area_cd": "A01",
                "pur_co_cd": "C0001",
                "pur_dt": "2026-10-09",
                "pur_itm_cd": "01",
                "pur_due_dt": "2026-10-31",
                "pur_rmk": "구매발주 비고",
                "pur_nm": "구매발주명",
                "pur_ctrt_nm": "계약명",
                "py_gv_cndtn": "월말 현금",
                "pur_n1st_cd": "01",
                "pur_n2nd_cd": "01",
                "pur_doc_file": None,
                "pur_doc_file_nm": None,
                "currCd": "USD",
            }
        },
    )

    area_cd: str = Field(..., max_length=10, description="지역코드")
    pur_co_cd: str = Field(..., max_length=20, description="매입처코드")

    pur_dt: date = Field(..., description="발주일자")
    pur_itm_cd: Optional[str] = Field(None, max_length=30, description="발주 품목코드")
    pur_due_dt: Optional[date] = Field(None, description="납기일")

    pur_rmk: Optional[str] = Field(None, description="비고")
    pur_nm: Optional[str] = Field(None, max_length=200, description="발주명")
    pur_ctrt_nm: Optional[str] = Field(None, max_length=200, description="계약명")
    py_gv_cndtn: Optional[str] = Field(None, max_length=200, description="지급조건")
    pur_n1st_cd: Optional[str] = Field(None, max_length=30, description="발주 1차 코드")
    pur_n2nd_cd: Optional[str] = Field(None, max_length=30, description="발주 2차 코드")

    # 파일이 넘어온 경우에만 갱신 (원 쿼리의 isNotNull 조건과 동일)
    pur_doc_file: Optional[bytes] = Field(None, description="첨부파일(있을 때만 갱신)")
    pur_doc_file_nm: Optional[str] = Field(None, max_length=200, description="첨부파일명")
    curr_cd: Optional[str] = Field(
        None,
        alias="currCd",
        max_length=20,
        description="통화코드(미입력 또는 NULL이면 기존값 유지)",
    )


class PurOrdMstUpdRes(BaseModel):
    rtn_cd: str
    rtn_msg: str

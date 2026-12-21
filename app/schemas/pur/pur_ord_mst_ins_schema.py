# app/schemas/pur/pur_ord_mst_ins_schema.py
from __future__ import annotations

from datetime import date
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class PurOrdMstInsReq(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
        json_schema_extra={
            "example": {
                "area_cd": "A01",
                "pur_co_cd": "C0001",
                "pur_dt": "2026-10-09",
                "pur_itm_cd": "01",
                "pur_due_dt": "2026-10-31",
                "pur_clz_flg": "N",
                "pur_rmk": "구매발주 비고",
                "pur_wk_cd": "WK001",
                "sl_rlse_no": None,
                "currCd": "KRW",
            }
        },
    )

    area_cd: str = Field(..., max_length=10, description="지역코드")
    pur_co_cd: str = Field(..., max_length=20, description="매입처코드")

    pur_dt: date = Field(..., description="발주일자")
    pur_itm_cd: Optional[str] = Field(None, max_length=30, description="발주 품목코드")
    pur_due_dt: Optional[date] = Field(None, description="납기일")

    pur_clz_flg: Optional[str] = Field(None, max_length=1, description="마감여부")
    pur_rmk: Optional[str] = Field(None, description="비고")

    pur_wk_cd: Optional[str] = Field(None, max_length=30, description="작업코드")
    sl_rlse_no: Optional[str] = Field(None, max_length=30, description="판매출고번호(연계)")
    curr_cd: Optional[str] = Field(
        None,
        alias="currCd",
        max_length=20,
        description="통화코드(미입력, NULL 또는 빈 문자열이면 KRW)",
    )


class PurOrdMstInsRes(BaseModel):
    rtn_cd: str
    rtn_msg: str
    pur_ord_no: Optional[str] = None

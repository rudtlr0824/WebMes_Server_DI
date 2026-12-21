# app/schemas/pur/pur_prc_mtrl_mst_list_schema.py
from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class PurPrcMtrlMstListReq(BaseModel):
    itm_grp_clss_cd: Optional[str] = Field(None, max_length=10, description="품목그룹분류코드")


class PurPrcMtrlMstListItem(BaseModel):
    rn: Optional[int] = Field(None, description="순번")

    itm_grp_clss_cd: Optional[str] = Field(None, description="품목그룹분류코드")
    itm_grp_clss_nm: Optional[str] = Field(None, description="품목그룹분류명")
    n1st_itm_grp_nm: Optional[str] = Field(None, description="품목 1차 그룹명")
    n2nd_itm_grp_nm: Optional[str] = Field(None, description="품목 2차 그룹명")

    itm_cd: Optional[str] = Field(None, description="품목코드")
    itm_nm: Optional[str] = Field(None, description="품목명")
    itm_sz_nm: Optional[str] = Field(None, description="품목규격명")

    co_nm: Optional[str] = Field(None, description="매입처명")

    cng_aply_dt: Optional[str] = Field(None, description="단가적용일자")

    uom_cd: Optional[str] = Field(None, description="단위코드")
    uom_nm: Optional[str] = Field(None, description="단위명")

    co_ut_prc: Optional[float] = Field(None, description="매입단가")
    curr_cd: Optional[str] = Field(None, description="통화코드")
    curr_nm: Optional[str] = Field(None, description="통화명")

    upd_dt: Optional[str] = Field(None, description="수정일자")
    chnl_cd: Optional[str] = Field(None, description="채널코드")


class PurPrcMtrlMstListRes(BaseModel):
    items: list[PurPrcMtrlMstListItem] = []

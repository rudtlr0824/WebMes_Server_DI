# app/schemas/pur/pur_prc_mtrl_dtl_list_schema.py
from __future__ import annotations

from datetime import date
from typing import Optional

from pydantic import BaseModel, Field


class PurPrcMtrlDtlListReq(BaseModel):
    itm_cd: str = Field(..., max_length=30, description="품목코드")

    co_itm_cd: Optional[str] = Field(None, max_length=30, description="거래처 품목코드(선택)")
    co_no: Optional[str] = Field(None, max_length=20, description="거래처번호(선택)")
    cng_aply_dt: Optional[date] = Field(None, description="단가적용일자(선택)")
    itm_bztp_flg: Optional[str] = Field(None, max_length=1, description="품목업태구분(선택)")

    only_latest: Optional[bool] = Field(None, description="최신 단가만 조회할지 여부(선택)")


class PurPrcMtrlDtlListItem(BaseModel):
    rn: Optional[int] = Field(None, description="순번(품목/거래처/업태 그룹 내 최신순)")

    co_no: Optional[str] = Field(None, description="거래처번호")
    co_nm: Optional[str] = Field(None, description="거래처명")

    cng_aply_dt: Optional[str] = Field(None, description="단가적용일자")
    co_ut_prc: Optional[float] = Field(None, description="매입단가")

    curr_cd: Optional[str] = Field(None, description="통화코드")
    curr_nm: Optional[str] = Field(None, description="통화명")

    mn_co_flg: Optional[int] = Field(None, description="주거래처여부(0/1)")
    crnt_prc_flg: Optional[int] = Field(None, description="현재단가여부(0/1)")
    cng_his_desc: Optional[str] = Field(None, description="변경이력설명")

    co_itm_cd: Optional[str] = Field(None, description="거래처 품목코드")
    co_itm_nm: Optional[str] = Field(None, description="거래처 품목명")

    itm_cd: Optional[str] = Field(None, description="품목코드")
    itm_bztp_flg: Optional[str] = Field(None, description="품목업태구분")

    chnl_cd: Optional[str] = Field(None, description="채널코드")


class PurPrcMtrlDtlListRes(BaseModel):
    items: list[PurPrcMtrlDtlListItem] = []

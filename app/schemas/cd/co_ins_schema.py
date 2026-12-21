from pydantic import BaseModel
from typing import Optional


class CoInsertRequest(BaseModel):
    coNo: str
    coNm: str
    coRgstNo: Optional[str] = None
    prsdNm: Optional[str] = None
    interrltCoCd: Optional[str] = None
    coClssCd: Optional[str] = None
    coTpCd: Optional[str] = None
    n1stBizCondCd: Optional[str] = None
    n1stBztpCd: Optional[str] = None
    n2ndBizCondCd: Optional[str] = None
    n2ndBztpCd: Optional[str] = None
    bseCurrCd: Optional[str] = None
    dueDtPrdDy: Optional[int] = None
    cntcManNm: Optional[str] = None
    cntcManPsnNm: Optional[str] = None
    cntcManPhnNo: Optional[str] = None
    cntcManEml: Optional[str] = None
    taxManNm: Optional[str] = None
    taxManPsnNm: Optional[str] = None
    taxManPhnNo: Optional[str] = None
    taxManEml: Optional[str] = None
    hdqtrAddr: Optional[str] = None
    hdqtrPhnNo: Optional[str] = None
    hdqtrFaxNo: Optional[str] = None
    deltFlg: Optional[str] = "N"
    purClzCd: Optional[str] = None
    coRmk: Optional[str] = None
    trdCateCd: Optional[str] = None
    acctHldNm: Optional[str] = None
    acctNo: Optional[str] = None
    billCd: Optional[str] = None
    bankCd: Optional[str] = None
    hmpgAddr: Optional[str] = None
    corpCd: Optional[str] = None


# ✅ 반드시 추가해야 하는 Response 클래스
class CoInsertResponse(BaseModel):
    message: str
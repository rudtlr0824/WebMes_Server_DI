from pydantic import BaseModel, field_validator
from typing import Optional


class CoUpdateRequest(BaseModel):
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
    hdqtrPstNo: Optional[str] = None
    hdqtrAddr: Optional[str] = None
    hdqtrPhnNo: Optional[str] = None
    hdqtrFaxNo: Optional[str] = None
    deltFlg: Optional[str] = None
    purClzCd: Optional[str] = None
    n2ndCntcManNm: Optional[str] = None
    n2ndCntcManPhnNo: Optional[str] = None
    n2ndCntcManEml: Optional[str] = None
    n2ndCntcManPsnNm: Optional[str] = None
    n1stAreaPstNo: Optional[str] = None
    n1stAreaAddr: Optional[str] = None
    n1stAreaPhnNo: Optional[str] = None
    n1stAreaFaxNo: Optional[str] = None
    n2ndAreaPstNo: Optional[str] = None
    n2ndAreaAddr: Optional[str] = None
    n2ndAreaPhnNo: Optional[str] = None
    n2ndAreaFaxNo: Optional[str] = None
    n1stAreaNm: Optional[str] = None
    n2ndAreaNm: Optional[str] = None
    hdqtrAreaNm: Optional[str] = None
    coRmk: Optional[str] = None
    trdCateCd: Optional[str] = None
    acctHldNm: Optional[str] = None
    acctNo: Optional[str] = None
    billCd: Optional[str] = None
    bankCd: Optional[str] = None
    hmpgAddr: Optional[str] = None
    corpCd: Optional[str] = None


    @field_validator("deltFlg")
    @classmethod
    def validate_delt_flg(cls, value):
        # 값이 없으면 기존 DB 값 유지
        if value is None:
            return value

        # 권고값은 Y/N만 허용
        if value not in ("Y", "N"):
            raise ValueError("deltFlg는 Y 또는 N만 입력 가능합니다.")

        return value


class CoUpdateResponse(BaseModel):
    message: str
from pydantic import BaseModel


class CoListResponse(BaseModel):

    coNo: str
    coNm: str
    coRgstNo: str
    prsdNm: str
    hdqtrPhnNo: str
    coTpNm: str

    n1stBizCondCd: str
    n1stBizCondNm: str
    n1stBztpCd: str
    n1stBztpNm: str

    coClssCd: str
    coClssNm: str
    coTpCd: str
    coTpNm2: str

    dueDtPrdDy: int
    bseCurrCd: str
    bseCurrNm: str

    interrltCoCd: str
    interrltCoNm: str

    deltFlg: str

    purClzCd: str
    purClzNm: str

    cntcManNm: str
    cntcManPsnNm: str
    cntcManPhnNo: str
    cntcManEml: str

    n2ndCntcManNm: str
    n2ndCntcManPhnNo: str
    n2ndCntcManEml: str
    n2ndCntcManPsnNm: str

    taxManNm: str
    taxManPhnNo: str
    taxManPsnNm: str
    taxManEml: str

    hdqtrPstNo: str
    hdqtrAddr: str
    hdqtrFaxNo: str

    n1stAreaPstNo: str
    n1stAreaAddr: str
    n1stAreaPhnNo: str
    n1stAreaFaxNo: str

    n2ndAreaPstNo: str
    n2ndAreaAddr: str
    n2ndAreaPhnNo: str
    n2ndAreaFaxNo: str

    n1stAreaNm: str
    n2ndAreaNm: str
    hdqtrAreaNm: str

    coRmk: str
    chnlCd: str
    corpCd: str
    
    trdCateNm: str
    trdCateCd: str

    acctHldNm: str
    acctNo: str

    billNm: str
    billCd: str

    bankCd: str
    bankNm: str

    hmpgAddr: str
    
    
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.schemas.cd.co_list_schema import CoListResponse


class CoListService:

    @staticmethod
    def get_co(db: Session, chnl_cd: str, co_no: str | None = None) -> list[CoListResponse]:

        sql = text("""
            EXEC dbo.SP_CD_CO_LIST
                 @CHNL_CD = :chnl_cd,
                 @CO_NO   = :co_no
        """)

        rows = db.execute(sql, {
            "chnl_cd": chnl_cd,
            "co_no": co_no
        }).fetchall()

        return [
            CoListResponse(
                coNo=row.CO_NO,
                coNm=row.CO_NM,
                coRgstNo=row.CO_RGST_NO,
                prsdNm=row.PRSD_NM,
                hdqtrPhnNo=row.HDQTR_PHN_NO,
                coTpNm=row.CO_TP_NM,

                n1stBizCondCd=row.N1ST_BIZ_COND_CD,
                n1stBizCondNm=row.N1ST_BIZ_COND_NM,
                n1stBztpCd=row.N1ST_BZTP_CD,
                n1stBztpNm=row.N1ST_BZTP_NM,

                coClssCd=row.CO_CLSS_CD,
                coClssNm=row.CO_CLSS_NM,
                coTpCd=row.CO_TP_CD,
                coTpNm2=row.CO_TP_NM,

                dueDtPrdDy=row.DUE_DT_PRD_DY,
                bseCurrCd=row.BSE_CURR_CD,
                bseCurrNm=row.BSE_CURR_NM,

                interrltCoCd=row.INTERRLT_CO_CD,
                interrltCoNm=row.INTERRLT_CO_NM,
                deltFlg=row.DELT_FLG,

                purClzCd=row.PUR_CLZ_CD,
                purClzNm=row.PUR_CLZ_NM,

                cntcManNm=row.CNTC_MAN_NM,
                cntcManPsnNm=row.CNTC_MAN_PSN_NM,
                cntcManPhnNo=row.CNTC_MAN_PHN_NO,
                cntcManEml=row.CNTC_MAN_EML,

                n2ndCntcManNm=row.N2ND_CNTC_MAN_NM,
                n2ndCntcManPhnNo=row.N2ND_CNTC_MAN_PHN_NO,
                n2ndCntcManEml=row.N2ND_CNTC_MAN_EML,
                n2ndCntcManPsnNm=row.N2ND_CNTC_MAN_PSN_NM,

                taxManNm=row.TAX_MAN_NM,
                taxManPhnNo=row.TAX_MAN_PHN_NO,
                taxManPsnNm=row.TAX_MAN_PSN_NM,
                taxManEml=row.TAX_MAN_EML,

                hdqtrPstNo=row.HDQTR_PST_NO,
                hdqtrAddr=row.HDQTR_ADDR,
                hdqtrFaxNo=row.HDQTR_FAX_NO,

                n1stAreaPstNo=row.N1ST_AREA_PST_NO,
                n1stAreaAddr=row.N1ST_AREA_ADDR,
                n1stAreaPhnNo=row.N1ST_AREA_PHN_NO,
                n1stAreaFaxNo=row.N1ST_AREA_FAX_NO,

                n2ndAreaPstNo=row.N2ND_AREA_PST_NO,
                n2ndAreaAddr=row.N2ND_AREA_ADDR,
                n2ndAreaPhnNo=row.N2ND_AREA_PHN_NO,
                n2ndAreaFaxNo=row.N2ND_AREA_FAX_NO,

                n1stAreaNm=row.N1ST_AREA_NM,
                n2ndAreaNm=row.N2ND_AREA_NM,
                hdqtrAreaNm=row.HDQTR_AREA_NM,

                coRmk=row.CO_RMK,
                chnlCd=row.CHNL_CD,
                corpCd=row.CORP_CD,
                
                trdCateNm=row.TRD_CATE_NM,
                trdCateCd=row.TRD_CATE_CD,

                acctHldNm=row.ACCT_HLD_NM,
                acctNo=row.ACCT_NO,

                billNm=row.BILL_NM,
                billCd=row.BILL_CD,

                bankCd=row.BANK_CD,
                bankNm=row.BANK_NM,

                hmpgAddr=row.HMPG_ADDR,
            )
            for row in rows
        ]
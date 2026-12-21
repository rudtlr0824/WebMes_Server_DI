from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.cd.co_ins_schema import (
    CoInsertRequest,
    CoInsertResponse
)


class CoInsertService:

    @staticmethod
    def insert_co(
        db: Session,
        chnl_cd: str,
        login_usr_id: str,
        payload: CoInsertRequest
    ):

        sql = text("""
            EXEC dbo.SP_CD_CO_INSERT
                @CHNL_CD = :chnl_cd,
                @CO_NO = :co_no,
                @CO_NM = :co_nm,
                @CO_RGST_NO = :co_rgst_no,
                @PRSD_NM = :prsd_nm,
                @INTERRLT_CO_CD = :interrlt_co_cd,
                @CO_CLSS_CD = :co_clss_cd,
                @CO_TP_CD = :co_tp_cd,
                @N1ST_BIZ_COND_CD = :n1st_biz_cond_cd,
                @N1ST_BZTP_CD = :n1st_bztp_cd,
                @N2ND_BIZ_COND_CD = :n2nd_biz_cond_cd,
                @N2ND_BZTP_CD = :n2nd_bztp_cd,
                @BSE_CURR_CD = :bse_curr_cd,
                @DUE_DT_PRD_DY = :due_dt_prd_dy,
                @CNTC_MAN_NM = :cntc_man_nm,
                @CNTC_MAN_PSN_NM = :cntc_man_psn_nm,
                @CNTC_MAN_PHN_NO = :cntc_man_phn_no,
                @CNTC_MAN_EML = :cntc_man_eml,
                @TAX_MAN_NM = :tax_man_nm,
                @TAX_MAN_PSN_NM = :tax_man_psn_nm,
                @TAX_MAN_PHN_NO = :tax_man_phn_no,
                @TAX_MAN_EML = :tax_man_eml,
                @HDQTR_ADDR = :hdqtr_addr,
                @HDQTR_PHN_NO = :hdqtr_phn_no,
                @HDQTR_FAX_NO = :hdqtr_fax_no,
                @DELT_FLG = :delt_flg,
                @PUR_CLZ_CD = :pur_clz_cd,
                @CO_RMK = :co_rmk,
                @TRD_CATE_CD = :trd_cate_cd,
                @ACCT_HLD_NM = :acct_hld_nm,
                @ACCT_NO = :acct_no,
                @BILL_CD = :bill_cd,
                @BANK_CD = :bank_cd,
                @HMPG_ADDR = :hmpg_addr,
                @CRE_USR_ID = :login_usr_id,
                @UPD_USR_ID = :login_usr_id,
                @CORP_CD = :corp_cd
        """)

        db.execute(sql, {
            "chnl_cd": chnl_cd,
            "co_no": payload.coNo,
            "co_nm": payload.coNm,
            "co_rgst_no": payload.coRgstNo,
            "prsd_nm": payload.prsdNm,
            "interrlt_co_cd": payload.interrltCoCd,
            "co_clss_cd": payload.coClssCd,
            "co_tp_cd": payload.coTpCd,
            "n1st_biz_cond_cd": payload.n1stBizCondCd,
            "n1st_bztp_cd": payload.n1stBztpCd,
            "n2nd_biz_cond_cd": payload.n2ndBizCondCd,
            "n2nd_bztp_cd": payload.n2ndBztpCd,
            "bse_curr_cd": payload.bseCurrCd,
            "due_dt_prd_dy": payload.dueDtPrdDy,
            "cntc_man_nm": payload.cntcManNm,
            "cntc_man_psn_nm": payload.cntcManPsnNm,
            "cntc_man_phn_no": payload.cntcManPhnNo,
            "cntc_man_eml": payload.cntcManEml,
            "tax_man_nm": payload.taxManNm,
            "tax_man_psn_nm": payload.taxManPsnNm,
            "tax_man_phn_no": payload.taxManPhnNo,
            "tax_man_eml": payload.taxManEml,
            "hdqtr_addr": payload.hdqtrAddr,
            "hdqtr_phn_no": payload.hdqtrPhnNo,
            "hdqtr_fax_no": payload.hdqtrFaxNo,
            "delt_flg": payload.deltFlg,
            "pur_clz_cd": payload.purClzCd,
            "co_rmk": payload.coRmk,
            "trd_cate_cd": payload.trdCateCd,
            "acct_hld_nm": payload.acctHldNm,
            "acct_no": payload.acctNo,
            "bill_cd": payload.billCd,
            "bank_cd": payload.bankCd,
            "hmpg_addr": payload.hmpgAddr,
            "corp_cd": payload.corpCd,
            "login_usr_id": login_usr_id
        })

        db.commit()

        return CoInsertResponse(message="거래처 등록 완료")
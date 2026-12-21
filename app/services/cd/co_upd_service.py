from sqlalchemy.orm import Session
from sqlalchemy import text

from app.schemas.cd.co_upd_schema import (
    CoUpdateRequest,
    CoUpdateResponse,
)


class CoUpdateService:

    @staticmethod
    def update_co(
        db: Session,
        chnl_cd: str,
        login_usr_id: str,
        payload: CoUpdateRequest
    ) -> CoUpdateResponse:

        # 거래처 수정 프로시저 실행
        # 주의:
        # 프로시저에 있는 파라미터는 서비스에서도 전부 넘겨야 수정됩니다.
        # 기존에는 coRmk, trdCateCd, deltFlg 등이 빠져 있어서 업데이트되지 않았습니다.
        sql = text("""
            EXEC dbo.SP_CD_CO_UPDATE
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

                @HDQTR_PST_NO = :hdqtr_pst_no,
                @HDQTR_ADDR = :hdqtr_addr,
                @HDQTR_PHN_NO = :hdqtr_phn_no,
                @HDQTR_FAX_NO = :hdqtr_fax_no,

                @DELT_FLG = :delt_flg,
                @PUR_CLZ_CD = :pur_clz_cd,

                @N2ND_CNTC_MAN_NM = :n2nd_cntc_man_nm,
                @N2ND_CNTC_MAN_PHN_NO = :n2nd_cntc_man_phn_no,
                @N2ND_CNTC_MAN_EML = :n2nd_cntc_man_eml,
                @N2ND_CNTC_MAN_PSN_NM = :n2nd_cntc_man_psn_nm,

                @N1ST_AREA_PST_NO = :n1st_area_pst_no,
                @N1ST_AREA_ADDR = :n1st_area_addr,
                @N1ST_AREA_PHN_NO = :n1st_area_phn_no,
                @N1ST_AREA_FAX_NO = :n1st_area_fax_no,

                @N2ND_AREA_PST_NO = :n2nd_area_pst_no,
                @N2ND_AREA_ADDR = :n2nd_area_addr,
                @N2ND_AREA_PHN_NO = :n2nd_area_phn_no,
                @N2ND_AREA_FAX_NO = :n2nd_area_fax_no,

                @N1ST_AREA_NM = :n1st_area_nm,
                @N2ND_AREA_NM = :n2nd_area_nm,
                @HDQTR_AREA_NM = :hdqtr_area_nm,

                @CO_RMK = :co_rmk,
                @TRD_CATE_CD = :trd_cate_cd,

                @ACCT_HLD_NM = :acct_hld_nm,
                @ACCT_NO = :acct_no,
                @BILL_CD = :bill_cd,
                @BANK_CD = :bank_cd,
                @HMPG_ADDR = :hmpg_addr,

                @CORP_CD = :corp_cd,
                @UPD_USR_ID = :login_usr_id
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

            "hdqtr_pst_no": payload.hdqtrPstNo,
            "hdqtr_addr": payload.hdqtrAddr,
            "hdqtr_phn_no": payload.hdqtrPhnNo,
            "hdqtr_fax_no": payload.hdqtrFaxNo,

            # DELT_FLG는 Y/N으로 넘김
            # N = 사용, Y = 미사용
            "delt_flg": payload.deltFlg,

            "pur_clz_cd": payload.purClzCd,

            "n2nd_cntc_man_nm": payload.n2ndCntcManNm,
            "n2nd_cntc_man_phn_no": payload.n2ndCntcManPhnNo,
            "n2nd_cntc_man_eml": payload.n2ndCntcManEml,
            "n2nd_cntc_man_psn_nm": payload.n2ndCntcManPsnNm,

            "n1st_area_pst_no": payload.n1stAreaPstNo,
            "n1st_area_addr": payload.n1stAreaAddr,
            "n1st_area_phn_no": payload.n1stAreaPhnNo,
            "n1st_area_fax_no": payload.n1stAreaFaxNo,

            "n2nd_area_pst_no": payload.n2ndAreaPstNo,
            "n2nd_area_addr": payload.n2ndAreaAddr,
            "n2nd_area_phn_no": payload.n2ndAreaPhnNo,
            "n2nd_area_fax_no": payload.n2ndAreaFaxNo,

            "n1st_area_nm": payload.n1stAreaNm,
            "n2nd_area_nm": payload.n2ndAreaNm,
            "hdqtr_area_nm": payload.hdqtrAreaNm,

            # 기존 메모에 업데이트 안 된다고 적혀 있던 항목
            # 서비스에서 누락되어 있었기 때문에 반드시 추가
            "co_rmk": payload.coRmk,
            "trd_cate_cd": payload.trdCateCd,

            "acct_hld_nm": payload.acctHldNm,
            "acct_no": payload.acctNo,
            "bill_cd": payload.billCd,
            "bank_cd": payload.bankCd,
            "hmpg_addr": payload.hmpgAddr,

            # 새로 추가한 법인코드
            "corp_cd": payload.corpCd,

            "login_usr_id": login_usr_id,
        })

        db.commit()

        return CoUpdateResponse(
            message="거래처 수정 완료"
        )
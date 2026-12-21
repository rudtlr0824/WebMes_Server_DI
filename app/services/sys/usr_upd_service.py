import base64
from sqlalchemy.orm import Session
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError
from app.schemas.sys.usr_upd_schema import (
    UsrUpdRequest,
    UsrUpdResponse,
)


class UsrUpdService:

    @staticmethod
    def update_user(
        *,
        db: Session,
        chnl_cd: str,
        usr_id: str,
        login_usr_id: str,
        payload: UsrUpdRequest,
    ) -> UsrUpdResponse:

        usr_img_bytes = None
        if payload.usrImg:
            try:
                usr_img_bytes = base64.b64decode(payload.usrImg)
            except Exception:
                usr_img_bytes = None

        sql = text("""
            EXEC dbo.SP_SYS_USR_UPDATE
                 @USR_ID         = :usr_id,
                 @USR_PWD        = :usr_pwd,
                 @USR_N1ST_NM    = :usr_n1st_nm,
                 @USR_LST_NM     = :usr_lst_nm,
                 @GRP_ID         = :grp_id,
                 @PHN_NO         = :phn_no,
                 @CELL_PHN_NO    = :cell_phn_no,
                 @EML_ID         = :eml_id,
                 @ADDR           = :addr,
                 @DTL_ADDR       = :dtl_addr,
                 @DELT_FLG       = :delt_flg,
                 @EMPE_NO        = :empe_no,
                 @RESDNT_RGST_NO = :resdnt_rgst_no,
                 @OFC_PSN_CD     = :ofc_psn_cd,
                 @JOIN_CO_DT     = :join_co_dt,
                 @RESGN_CO_DT    = :resgn_co_dt,
                 @LAST_ORD_NO    = :last_ord_no,
                 @USR_IMG        = :usr_img,
                 @SGN_NM         = :sgn_nm,
                 @TM_PAY_FLG     = :tm_pay_flg,
                 @TM_PAY_AMT     = :tm_pay_amt,
                 @EMP_LOC_CD     = :emp_loc_cd,
                 @LOGIN_USR_ID   = :login_usr_id,
                 @CHNL_CD        = :chnl_cd
        """)

        params = {
            "usr_id": usr_id,
            "usr_pwd": payload.usrPwd,
            "usr_n1st_nm": payload.usrN1stNm,
            "usr_lst_nm": payload.usrLstNm,
            "grp_id": payload.grpId,
            "phn_no": payload.phnNo,
            "cell_phn_no": payload.cellPhnNo,
            "eml_id": payload.emlId,
            "addr": payload.addr,
            "dtl_addr": payload.dtlAddr,
            "delt_flg": payload.deltFlg,
            "empe_no": payload.empeNo,
            "resdnt_rgst_no": payload.resdntRgstNo,
            "ofc_psn_cd": payload.ofcPsnCd,
            "join_co_dt": payload.joinCoDt,
            "resgn_co_dt": payload.resgnCoDt,
            "last_ord_no": payload.lastOrdNo,
            "usr_img": usr_img_bytes,
            "sgn_nm": payload.sgnNm,
            "tm_pay_flg": payload.tmPayFlg,
            "tm_pay_amt": payload.tmPayAmt,
            "emp_loc_cd": payload.empLocCd,
            "login_usr_id": login_usr_id,
            "chnl_cd": chnl_cd,
        }

        try:
            db.execute(sql, params)
            db.commit()

            return UsrUpdResponse(
                rtnCd="OK",
                rtnMsg="사용자 수정 성공"
            )

        except DBAPIError as e:
            db.rollback()
            return UsrUpdResponse(
                rtnCd="ERR",
                rtnMsg=str(e.orig)
            )

        except Exception as e:
            db.rollback()
            return UsrUpdResponse(
                rtnCd="ERR",
                rtnMsg=str(e)
            )
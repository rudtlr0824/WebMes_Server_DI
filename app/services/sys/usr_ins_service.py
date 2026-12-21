import base64
from sqlalchemy.orm import Session
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError, IntegrityError
from app.schemas.sys.usr_ins_schema import (
    UsrInsRequest,
    UsrInsResponse,
)


class UsrInsService:

    @staticmethod
    def insert_user(
        *,
        db: Session,
        chnl_cd: str,
        login_usr_id: str,
        payload: UsrInsRequest,
    ) -> UsrInsResponse:

        # 1. 사용자 ID 중복 체크
        dup_sql = text("""
            SELECT COUNT(*) AS CNT
            FROM TB_SYS_USR
            WHERE CHNL_CD = :chnl_cd
              AND USR_ID = :usr_id
        """)

        dup_cnt = db.execute(
            dup_sql,
            {
                "chnl_cd": chnl_cd,
                "usr_id": payload.usrId,
            }
        ).scalar()

        if dup_cnt and dup_cnt > 0:
            return UsrInsResponse(
                rtnCd="DUP",
                rtnMsg="이미 존재하는 사용자 ID입니다."
            )

        # 2. 사용자 이미지 base64 변환
        usr_img_bytes = None
        if payload.usrImg:
            try:
                usr_img_bytes = base64.b64decode(payload.usrImg)
            except Exception:
                usr_img_bytes = None

        sql = text("""
            EXEC dbo.SP_SYS_USR_INS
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
            "usr_id": payload.usrId,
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

            return UsrInsResponse(
                rtnCd="OK",
                rtnMsg="사용자 등록 성공"
            )

        except IntegrityError:
            db.rollback()
            return UsrInsResponse(
                rtnCd="DUP",
                rtnMsg="이미 존재하는 사용자 ID입니다."
            )

        except DBAPIError as e:
            db.rollback()
            return UsrInsResponse(
                rtnCd="ERR",
                rtnMsg=f"DB 오류: {str(e.orig)}"
            )

        except Exception as e:
            db.rollback()
            return UsrInsResponse(
                rtnCd="ERR",
                rtnMsg=f"서버 오류: {str(e)}"
            )
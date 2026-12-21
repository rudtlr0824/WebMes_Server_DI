from sqlalchemy.orm import Session
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError, IntegrityError
from app.schemas.sys.sys_cd_dtl_ins_schema import (
    SysCdDtlInsertRequest,
    SysCdDtlInsertResponse,
)


DUPLICATE_CODE_MESSAGE = "이미 등록된 코드입니다."


class DuplicateCodeError(Exception):
    pass


class SysCdDtlInsertService:

    @staticmethod
    def insert_sys_cd_detail(
        *,
        db: Session,
        chnl_cd: str,
        login_usr_id: str,
        payload: SysCdDtlInsertRequest,
    ) -> SysCdDtlInsertResponse:

        sql = text("""
            EXEC dbo.SP_SYS_CD_DTL_INSERT
                 @CLSS_TP_CD   = :clss_tp_cd,
                 @CLSS_CD      = :clss_cd,
                 @CLSS_DESC    = :clss_desc,
                 @USE_END_DT   = :use_end_dt,
                 @CLSS_ORD_SEQ = :clss_ord_seq,
                 @DELT_FLG     = :delt_flg,
                 @USR_ID       = :usr_id,
                 @CHNL_CD      = :chnl_cd
        """)

        try:
            db.execute(
                sql,
                {
                    "clss_tp_cd": payload.clssTpCd,
                    "clss_cd": payload.clssCd,
                    "clss_desc": payload.clssDesc,
                    "use_end_dt": payload.useEndDt,
                    "clss_ord_seq": payload.clssOrdSeq,
                    "delt_flg": payload.deltFlg,
                    "usr_id": login_usr_id,
                    "chnl_cd": chnl_cd,
                },
            )

            db.commit()

        except IntegrityError as exc:
            db.rollback()
            db_message = str(exc.orig)
            if "2601" in db_message or "2627" in db_message:
                raise DuplicateCodeError(DUPLICATE_CODE_MESSAGE) from exc
            raise

        except DBAPIError as exc:
            db.rollback()
            if DUPLICATE_CODE_MESSAGE in str(exc.orig):
                raise DuplicateCodeError(DUPLICATE_CODE_MESSAGE) from exc
            raise

        except Exception:
            db.rollback()
            raise

        return SysCdDtlInsertResponse(message="시스템분류코드 디테일이 등록되었습니다.")

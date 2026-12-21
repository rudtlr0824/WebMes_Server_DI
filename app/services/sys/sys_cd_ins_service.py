from sqlalchemy.orm import Session
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError, IntegrityError
from app.schemas.sys.sys_cd_ins_schema import (
    SysCdInsertRequest,
    SysCdInsertResponse,
)


DUPLICATE_CODE_MESSAGE = "이미 등록된 코드입니다."


class DuplicateCodeError(Exception):
    pass


class SysCdInsertService:

    @staticmethod
    def insert_sys_cd(
        *,
        db: Session,
        chnl_cd: str,
        login_usr_id: str,
        payload: SysCdInsertRequest,
    ) -> SysCdInsertResponse:

        sql = text("""
            EXEC dbo.SP_SYS_CD_INSERT
                 @CLSS_TP_CD   = :clss_tp_cd,
                 @CLSS_TP_NM   = :clss_tp_nm,
                 @SYS_FLG      = :sys_flg,
                 @SYS_AREA_CD  = :sys_area_cd,
                 @CLSS_CD_DESC = :clss_cd_desc,
                 @DELT_FLG     = :delt_flg,
                 @USR_ID       = :usr_id,
                 @CHNL_CD      = :chnl_cd
        """)

        try:
            db.execute(
                sql,
                {
                    "clss_tp_cd": payload.clssTpCd,
                    "clss_tp_nm": payload.clssTpNm,
                    "sys_flg": payload.sysFlg,
                    "sys_area_cd": payload.sysAreaCd,
                    "clss_cd_desc": payload.clssCdDesc,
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

        return SysCdInsertResponse(message="시스템분류코드가 등록되었습니다.")

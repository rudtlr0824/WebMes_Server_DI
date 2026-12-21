from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.sys.sys_cd_upd_schema import (
    SysCdUpdateRequest,
    SysCdUpdateResponse,
)


class SysCdUpdateService:

    @staticmethod
    def update_sys_cd(
        *,
        db: Session,
        chnl_cd: str,
        login_usr_id: str,
        payload: SysCdUpdateRequest,
    ) -> SysCdUpdateResponse:

        sql = text("""
            EXEC dbo.SP_SYS_CD_UPDATE
                 @CLSS_TP_CD   = :clss_tp_cd,
                 @CLSS_TP_NM   = :clss_tp_nm,
                 @SYS_FLG      = :sys_flg,
                 @SYS_AREA_CD  = :sys_area_cd,
                 @CLSS_CD_DESC = :clss_cd_desc,
                 @DELT_FLG     = :delt_flg,
                 @USR_ID       = :usr_id,
                 @CHNL_CD      = :chnl_cd
        """)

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

        return SysCdUpdateResponse(message="시스템분류코드가 수정되었습니다.")
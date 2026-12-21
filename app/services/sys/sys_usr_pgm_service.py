import base64
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.sys.sys_usr_pgm_schema import SysUsrPgmResponse


class SysUsrPgmService:

    @staticmethod
    def get_user_program_list(
        *,
        db: Session,
        chnl_cd: str,
        grp_id: str | None = None,
        usr_id: str | None = None,
    ) -> list[SysUsrPgmResponse]:

        sql = text("""
            EXEC dbo.SP_SYS_USR_PGM_LIST
                 @CHNL_CD = :chnl_cd,
                 @GRP_ID  = :grp_id,
                 @USR_ID  = :usr_id
        """)

        rows = db.execute(sql, {
            "chnl_cd": chnl_cd,
            "grp_id": grp_id,
            "usr_id": usr_id,
        }).fetchall()

        return [
            SysUsrPgmResponse(
                mdlId=row.MDL_ID,
                prntMdlId=row.PRNT_MDL_ID,
                mdlNm=row.MDL_NM,
                visFlg=row.VIS_FLG,
                updFlg=row.UPD_FLG,
                pgmCd=row.PGM_CD,
                chnlCd=row.CHNL_CD,
                # IMAGE가 varbinary라서 base64 문자열로 변환
                image=base64.b64encode(row.IMAGE).decode("utf-8") if row.IMAGE else None,
            )
            for row in rows
        ]
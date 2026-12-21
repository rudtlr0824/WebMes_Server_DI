from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.sys.sys_cd_schema import SysCdListResponse


class SysCdService:

    @staticmethod
    def get_sys_cd_list(
        *,
        db: Session,
        chnl_cd: str,
    ) -> list[SysCdListResponse]:

        sql = text("""
            EXEC dbo.SP_SYS_CD_LIST
                 @CHNL_CD = :chnl_cd
        """)

        result = db.execute(sql, {"chnl_cd": chnl_cd})
        rows = result.fetchall()

        return [
            SysCdListResponse(
                clssTpCd=row.CLSS_TP_CD,
                clssTpNm=row.CLSS_TP_NM,
                sysFlg=row.SYS_FLG,
                sysAreaCd=row.SYS_AREA_CD,
                clssCdDesc=row.CLSS_CD_DESC,
                deltFlg=row.DELT_FLG,
                chnlCd=row.CHNL_CD,
            )
            for row in rows
        ]
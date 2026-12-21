from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.sys.usr_list_schema import (
    UsrListItem,
    UsrListResponse,
)


class UsrListService:

    @staticmethod
    def get_usr_list(
        *,
        db: Session,
        chnl_cd: str,
    ) -> UsrListResponse:

        sql = text("""
            EXEC dbo.SP_SYS_USR_LIST
                 @CHNL_CD = :chnl_cd
        """)

        rows = db.execute(
            sql,
            {"chnl_cd": chnl_cd}
        ).fetchall()

        data = [
            UsrListItem(
                grpId=row.GRP_ID,
                grpNm=row.GRP_NM,
                grpDesc=row.GRP_DESC,
                prntGrpId=row.PRNT_GRP_ID,
                prntGrpNm=row.PRNT_GRP_NM,
                usrId=row.USR_ID,
                usrN1stNm=row.USR_N1ST_NM,
                isGroup=row.IS_GROUP,
                deltFlg=row.DELT_FLG,
                chnlCd=row.CHNL_CD,
            )
            for row in rows
        ]

        return UsrListResponse(
            rtnCd="OK",
            rtnMsg="조회 성공",
            data=data,
        )

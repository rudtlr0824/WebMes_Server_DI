from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.cd.itm_grp_dtl_list_schema import ItmGrpDtlListResponse


class ItmGrpDtlListService:

    @staticmethod
    def get_item_group_detail_list(
        *,
        db: Session,
        chnl_cd: str,
        n1st_itm_grp_cd: str,
        itm_grp_clss_cd: str,
    ) -> list[ItmGrpDtlListResponse]:

        sql = text("""
            EXEC dbo.SP_CD_ITM_GRP_DTL_LIST
                 @CHNL_CD = :chnl_cd,
                 @N1ST_ITM_GRP_CD = :n1st_itm_grp_cd,
                 @ITM_GRP_CLSS_CD = :itm_grp_clss_cd
        """)

        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "n1st_itm_grp_cd": n1st_itm_grp_cd,
                "itm_grp_clss_cd": itm_grp_clss_cd,
            },
        )

        rows = result.fetchall()

        return [
            ItmGrpDtlListResponse(
                itmGrpCd=row.ITM_GRP_CD,
                itmGrpNm=row.ITM_GRP_NM,
                itmGrpClssCd=row.ITM_GRP_CLSS_CD,
                itmGrpClssNm=row.ITM_GRP_CLSS_NM,
                prntItmGrpCd=row.PRNT_ITM_GRP_CD,
                deltFlg=row.DELT_FLG,
                itmGrpRpNm=row.ITM_GRP_RP_NM,
                chnlCd=row.CHNL_CD,
            )
            for row in rows
        ]
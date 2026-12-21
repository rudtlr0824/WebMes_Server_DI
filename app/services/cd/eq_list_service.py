from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.cd.eq_list_schema import EqListResponse
import base64


class EqListService:

    @staticmethod
    def get_eq_list(
        *,
        db: Session,
        chnl_cd: str,
    ) -> list[EqListResponse]:

        sql = text("""
            EXEC dbo.SP_CD_EQ_LIST
                 @CHNL_CD = :chnl_cd
        """)

        result = db.execute(sql, {"chnl_cd": chnl_cd})
        rows = result.fetchall()

        return [
            EqListResponse(
                rn=row.RN,
                prodEqNo=row.PROD_EQ_NO,
                eqMdlNm=row.EQ_MDL_NM,
                eqNm=row.EQ_NM,
                eqSzNm=row.EQ_SZ_NM,
                mnMtrCsmCtnt=row.MN_MTR_CSM_CTNT,
                eqQty=row.EQ_QTY,
                eqMkrNm=row.EQ_MKR_NM,
                eqPurAmt=row.EQ_PUR_AMT,
                eqPurYrmon=row.EQ_PUR_YRMON,
                eqGrdCd=row.EQ_GRD_CD,
                ballStarAreaCtnt=row.BALL_STAR_AREA_CTNT,
                usgDesc=row.USG_DESC,
                eqLocCd=row.EQ_LOC_CD,
                eqLocNm=row.EQ_LOC_NM,
                eqDesc=row.EQ_DESC,
                chnlCd=row.CHNL_CD,
                inspDt=row.INSP_DT,
                eqImg=(
                    base64.b64encode(row.EQ_IMG).decode("utf-8")
                    if row.EQ_IMG else None
                ),
                eqSnorNo=row.EQ_SNOR_NO,
                eqSnorImg=(
                    base64.b64encode(row.EQ_SNOR_IMG).decode("utf-8")
                    if row.EQ_SNOR_IMG else None
                ),
                eqTpCd=row.EQ_TP_CD,
                eqTpNm=row.EQ_TP_NM,
            )
            for row in rows
        ]
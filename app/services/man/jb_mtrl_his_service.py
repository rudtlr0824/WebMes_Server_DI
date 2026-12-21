from sqlalchemy.orm import Session
from sqlalchemy import text

from app.schemas.man.jb_mtrl_his_schema import (
    JbMtrlHisItem,
    JbMtrlHisResponse,
)


class JbMtrlHisService:

    @staticmethod
    def get_list(
        *,
        db: Session,
        chnl_cd: str,
        ord_no: str,
    ) -> JbMtrlHisResponse:

        sql = text("""
            EXEC dbo.SP_JB_MTRL_HIS
                 @CHNL_CD = :chnl_cd,
                 @ORD_NO  = :ord_no
        """)

        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "ord_no": ord_no,
            },
        )

        rows = result.fetchall()

        data = [
            JbMtrlHisItem(
                ordNo=row.ORD_NO,
                ordSeq=row.ORD_SEQ,
                insrlNo=row.INSRL_NO,
                insrlSeq=row.INSRL_SEQ,

                itmCd=row.ITM_CD,
                itmNm=row.ITM_NM,
                itmSzNm=row.ITM_SZ_NM,

                inaudQty=row.INAUD_QTY,
                creDt=row.CRE_DT,
                inaudRmk=row.INAUD_RMK,
            )
            for row in rows
        ]

        return JbMtrlHisResponse(
            rtnCd="OK",
            rtnMsg="조회 완료",
            data=data,
        )
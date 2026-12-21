from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.cd.mold_list_schema import (
    MoldItem,
    MoldListResponse,
)


class MoldListService:

    @staticmethod
    def get_mold_list(
        *,
        db: Session,
        chnl_cd: str,
    ) -> MoldListResponse:

        sql = text("""
            EXEC dbo.SP_CD_MOLD_LIST
                 @CHNL_CD = :chnl_cd
        """)

        result = db.execute(sql, {
            "chnl_cd": chnl_cd
        })

        rows = result.fetchall()

        data = [
            MoldItem(
                rn=row.RN,
                chnlCd=row.CHNL_CD,
                moldNo=row.MOLD_NO,
                moldSeq=row.MOLD_SEQ,
                gbn=row.GBN,
                moldNm=row.MOLD_NM,
                moldSz=row.MOLD_SZ,
                itmCd=row.ITM_CD,
                itmNm=row.ITM_NM,
                moldMakeDt=str(row.MOLD_MAKE_DT) if row.MOLD_MAKE_DT else None,
                moldGrdCd=row.MOLD_GRD_CD,
                gnteShotQty=row.GNTE_SHOT_QTY,
                makeCoCd=row.MAKE_CO_CD,
                makeCoNm=row.MAKE_CO_NM,
                useShotQty=row.USE_SHOT_QTY,
                moldCapaQty=row.MOLD_CAPA_QTY,
                cycTime=row.CYC_TIME,
                prsCd=row.PRS_CD,
                prsNm=row.PRS_NM,
                prsureVal=row.PRSURE_VAL,
                discrdDt=row.DISCRD_DT,
                discrdRsn=row.DISCRD_RSN,
                moldRmk=row.MOLD_RMK,
                deltFlg=row.DELT_FLG,
                uomWgt=row.UOM_WGT,
                uomRunWgt=row.UOM_RUN_WGT,
            )
            for row in rows
        ]

        return MoldListResponse(
            result=1,
            message="조회되었습니다.",
            data=data,
        )
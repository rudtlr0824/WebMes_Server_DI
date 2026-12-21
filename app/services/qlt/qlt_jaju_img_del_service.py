from sqlalchemy.orm import Session
from sqlalchemy import text

from app.schemas.qlt.qlt_jaju_img_del_schema import (
    QltJajuImgDelRequest,
    QltJajuImgDelResponse,
)


class QltJajuImgDelService:

    @staticmethod
    def delete_qlt_jaju_img(
        *,
        db: Session,
        chnl_cd: str,
        req: QltJajuImgDelRequest,
    ) -> QltJajuImgDelResponse:

        sql = text("""
            EXEC dbo.SP_QLT_JAJU_IMG_DELETE
                 @CHNL_CD      = :chnl_cd,
                 @ITM_CD       = :itm_cd
        """)

        row = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "itm_cd": req.itmCd
            },
        ).mappings().first()

        db.commit()

        return QltJajuImgDelResponse(
            rtnCd=row.get("RTN_CD", "OK") if row else "OK",
            rtnMsg=row.get("RTN_MSG", "삭제되었습니다.") if row else "삭제되었습니다.",
            rowCount=row.get("ROW_COUNT", 0) if row else 0,
        )
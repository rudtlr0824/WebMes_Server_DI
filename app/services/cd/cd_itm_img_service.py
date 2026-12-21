import base64

from sqlalchemy.orm import Session
from sqlalchemy import text

from app.schemas.cd.cd_itm_img_schema import CdItmImgResponse


class CdItmImgService:

    @staticmethod
    def get_item_image(
        *,
        db: Session,
        chnl_cd: str,
        itm_cd: str,
    ) -> CdItmImgResponse | None:

        sql = text("""
            EXEC dbo.SP_CD_ITM_IMG
                 @CHNL_CD = :chnl_cd,
                 @ITM_CD  = :itm_cd
        """)

        row = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "itm_cd": itm_cd,
            },
        ).fetchone()

        if not row:
            return None

        return CdItmImgResponse(
            itmCd=row.ITM_CD,
            img=(
                base64.b64encode(row.IMG).decode("utf-8")
                if row.IMG else None
            ),
            chnlCd=row.CHNL_CD,
        )

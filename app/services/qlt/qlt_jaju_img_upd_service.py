from sqlalchemy.orm import Session
from sqlalchemy import text
import base64

from app.schemas.qlt.qlt_jaju_img_upd_schema import (
    QltJajuImgUpdRequest,
    QltJajuImgUpdResponse,
)


class QltJajuImgUpdService:

    @staticmethod
    def update_qlt_jaju_img(
        *,
        db: Session,
        chnl_cd: str,
        usr_id: str,
        req: QltJajuImgUpdRequest,
    ) -> QltJajuImgUpdResponse:

        insp_itm_img = None

        if req.inspItmImg:
            base64_str = req.inspItmImg

            if "," in base64_str:
                base64_str = base64_str.split(",", 1)[1]

            insp_itm_img = base64.b64decode(base64_str)

        sql = text("""
            EXEC dbo.SP_QLT_JAJU_IMG_UPDATE
                 @ITM_CD       = :itm_cd,
                 @ITM_NM       = :itm_nm,
                 @ITM_CAR_NM   = :itm_car_nm,
                 @INSP_ITM_IMG = :insp_itm_img,
                 @UPD_USR_ID   = :upd_usr_id,
                 @CHNL_CD      = :chnl_cd,
                 @CUST_ITM_CD  = :cust_itm_cd
        """)

        row = db.execute(
            sql,
            {
                "itm_cd": req.itmCd,
                "itm_nm": req.itmNm,
                "itm_car_nm": req.itmCarNm,
                "insp_itm_img": insp_itm_img,
                "upd_usr_id": usr_id,
                "chnl_cd": chnl_cd,
                "cust_itm_cd": req.custItmCd,
            },
        ).mappings().first()

        db.commit()

        return QltJajuImgUpdResponse(
            rtnCd=row.get("RTN_CD", "OK") if row else "OK",
            rtnMsg=row.get("RTN_MSG", "수정되었습니다.") if row else "수정되었습니다.",
            rowCount=row.get("ROW_COUNT", 0) if row else 0,
        )
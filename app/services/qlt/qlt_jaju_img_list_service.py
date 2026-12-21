from sqlalchemy.orm import Session
from sqlalchemy import text
import base64

from app.schemas.qlt.qlt_jaju_img_list_schema import (
    QltJajuImgListItem,
    QltJajuImgListResponse,
)


class QltJajuImgListService:

    @staticmethod
    def get_qlt_jaju_img_list(
        *,
        db: Session,
        chnl_cd: str,
        itm_cd: str,
    ) -> QltJajuImgListResponse:

        sql = text("""
            EXEC dbo.SP_QLT_JAJU_IMG_LIST
                 @CHNL_CD = :chnl_cd,
                 @ITM_CD  = :itm_cd
        """)

        rows = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "itm_cd": itm_cd,
            },
        ).mappings().all()

        data = []

        for row in rows:
            img = row.get("INSP_ITM_IMG")

            insp_itm_img = ""

            if img is not None:
                img_bytes = bytes(img)

                if len(img_bytes) > 0:
                    base64_img = base64.b64encode(img_bytes).decode("utf-8")

                    # PDF 뷰어에서 바로 표시 가능하도록 data URL 형태로 반환
                    insp_itm_img = f"data:application/pdf;base64,{base64_img}"

            data.append(
                QltJajuImgListItem(
                    itmCd=row.get("ITM_CD"),
                    itmNm=row.get("ITM_NM"),
                    itmCarNm=row.get("ITM_CAR_NM"),
                    inspItmImg=insp_itm_img,
                    chnlCd=row.get("CHNL_CD"),
                    custItmCd=row.get("CUST_ITM_CD"),
                )
            )

        return QltJajuImgListResponse(
            rtnCd="OK",
            rtnMsg="조회되었습니다.",
            data=data,
        )
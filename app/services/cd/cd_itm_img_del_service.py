from sqlalchemy.orm import Session
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

from app.schemas.cd.cd_itm_img_del_schema import CdItmImgDelResponse


class CdItmImgDelService:

    @staticmethod
    def delete_item_image(
        *,
        db: Session,
        chnl_cd: str,
        itm_cd: str,
    ) -> CdItmImgDelResponse:

        sql = text("""
            EXEC dbo.SP_CD_ITM_IMG_DELETE
                 @CHNL_CD = :chnl_cd,
                 @ITM_CD  = :itm_cd
        """)

        params = {
            "chnl_cd": chnl_cd,
            "itm_cd": itm_cd,
        }

        try:
            result = db.execute(sql, params)
            row = result.fetchone()

            if not row or row.AFFECTED_ROWS == 0:
                db.rollback()
                return CdItmImgDelResponse(
                    rtnCd="NOT_FOUND",
                    rtnMsg="삭제할 품목 이미지가 없습니다."
                )

            db.commit()

            return CdItmImgDelResponse(
                rtnCd="OK",
                rtnMsg="품목 이미지 삭제 성공"
            )

        except DBAPIError as e:
            db.rollback()
            return CdItmImgDelResponse(
                rtnCd="ERR",
                rtnMsg=f"DB 오류: {str(e.orig)}"
            )

        except Exception as e:
            db.rollback()
            return CdItmImgDelResponse(
                rtnCd="ERR",
                rtnMsg=f"서버 오류: {str(e)}"
            )

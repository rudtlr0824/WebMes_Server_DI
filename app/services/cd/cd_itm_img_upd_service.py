from sqlalchemy.orm import Session
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

from app.schemas.cd.cd_itm_img_upd_schema import CdItmImgUpdResponse


class CdItmImgUpdService:

    @staticmethod
    def update_item_image(
        *,
        db: Session,
        chnl_cd: str,
        login_usr_id: str,
        itm_cd: str,
        img: bytes,
    ) -> CdItmImgUpdResponse:

        sql = text("""
            EXEC dbo.SP_CD_ITM_IMG_UPDATE
                 @CHNL_CD    = :chnl_cd,
                 @ITM_CD     = :itm_cd,
                 @IMG        = :img,
                 @UPD_USR_ID = :upd_usr_id
        """)

        params = {
            "chnl_cd": chnl_cd,
            "itm_cd": itm_cd,
            "img": img,
            "upd_usr_id": login_usr_id,
        }

        try:
            result = db.execute(sql, params)
            row = result.fetchone()

            if not row or row.AFFECTED_ROWS == 0:
                db.rollback()
                return CdItmImgUpdResponse(
                    rtnCd="NOT_FOUND",
                    rtnMsg="수정할 품목 이미지가 없습니다."
                )

            db.commit()

            return CdItmImgUpdResponse(
                rtnCd="OK",
                rtnMsg="품목 이미지 수정 성공"
            )

        except DBAPIError as e:
            db.rollback()
            return CdItmImgUpdResponse(
                rtnCd="ERR",
                rtnMsg=f"DB 오류: {str(e.orig)}"
            )

        except Exception as e:
            db.rollback()
            return CdItmImgUpdResponse(
                rtnCd="ERR",
                rtnMsg=f"서버 오류: {str(e)}"
            )

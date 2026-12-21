from sqlalchemy.orm import Session
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError, IntegrityError

from app.schemas.cd.cd_itm_img_ins_schema import CdItmImgInsResponse


class CdItmImgInsService:

    @staticmethod
    def insert_item_image(
        *,
        db: Session,
        chnl_cd: str,
        login_usr_id: str,
        itm_cd: str,
        img: bytes,
    ) -> CdItmImgInsResponse:

        sql = text("""
            EXEC dbo.SP_CD_ITM_IMG_INSERT
                 @CHNL_CD    = :chnl_cd,
                 @ITM_CD     = :itm_cd,
                 @IMG        = :img,
                 @CRE_USR_ID = :cre_usr_id,
                 @UPD_USR_ID = :upd_usr_id
        """)

        params = {
            "chnl_cd": chnl_cd,
            "itm_cd": itm_cd,
            "img": img,
            "cre_usr_id": login_usr_id,
            "upd_usr_id": login_usr_id,
        }

        try:
            db.execute(sql, params)
            db.commit()

            return CdItmImgInsResponse(
                rtnCd="OK",
                rtnMsg="품목 이미지 등록 성공"
            )

        except IntegrityError:
            db.rollback()
            return CdItmImgInsResponse(
                rtnCd="DUP",
                rtnMsg="이미 등록된 품목 이미지입니다."
            )

        except DBAPIError as e:
            db.rollback()
            return CdItmImgInsResponse(
                rtnCd="ERR",
                rtnMsg=f"DB 오류: {str(e.orig)}"
            )

        except Exception as e:
            db.rollback()
            return CdItmImgInsResponse(
                rtnCd="ERR",
                rtnMsg=f"서버 오류: {str(e)}"
            )

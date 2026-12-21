from decimal import Decimal

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.inaud.inaud_igf_del_schema import (
    InaudIgfDeleteResponse,
)


class InaudIgfDeleteService:
    """
    생산불출 삭제 서비스
    """

    @staticmethod
    def delete(
        *,
        db: Session,
        chnl_cd: str,
        insrl_no: str,
        insrl_seq: Decimal,
    ) -> InaudIgfDeleteResponse:
        """
        생산불출 상세 한 건과 필요 시 마스터를 삭제한다.
        """

        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        insrl_no = insrl_no.strip() if insrl_no else ""

        if not chnl_cd:
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")

        if not insrl_no:
            raise ValueError("생산불출번호는 필수입니다.")

        if insrl_seq is None:
            raise ValueError("생산불출 상세 순번은 필수입니다.")

        if insrl_seq <= 0:
            raise ValueError("생산불출 상세 순번은 1 이상이어야 합니다.")

        sql = text("""
            EXEC dbo.SP_INAUD_IGF_DELETE
                 @CHNL_CD   = :chnl_cd,
                 @INSRL_NO  = :insrl_no,
                 @INSRL_SEQ = :insrl_seq
        """)

        try:
            result = db.execute(
                sql,
                {
                    "chnl_cd": chnl_cd,
                    "insrl_no": insrl_no,
                    "insrl_seq": insrl_seq,
                },
            )

            row = result.mappings().first()

            if row is None:
                raise RuntimeError(
                    "생산불출 삭제 결과를 확인할 수 없습니다."
                )

            db.commit()

            return InaudIgfDeleteResponse(
                rtnCd=row.get("RTN_CD"),
                rtnMsg=row.get("RTN_MSG"),
                insrlNo=row.get("INSRL_NO"),
                insrlSeq=row.get("INSRL_SEQ"),
            )

        except Exception:
            db.rollback()
            raise

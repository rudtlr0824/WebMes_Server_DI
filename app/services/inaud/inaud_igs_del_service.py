from decimal import Decimal

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.inaud.inaud_igs_del_schema import (
    InaudIgsDeleteResponse,
)


class InaudIgsDeleteService:
    """
    판매등록 내역 삭제 서비스
    """

    @staticmethod
    def delete(
        *,
        db: Session,
        chnl_cd: str,
        sl_ord_no: str,
        sl_ord_seq: Decimal,
        insrl_no: str,
        insrl_seq: Decimal,
    ) -> InaudIgsDeleteResponse:
        """
        판매등록 내역 한 건과 연결된 수불 상세 한 건을 삭제한다.
        """

        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        sl_ord_no = sl_ord_no.strip() if sl_ord_no else ""
        insrl_no = insrl_no.strip() if insrl_no else ""

        if not chnl_cd:
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")

        if not sl_ord_no:
            raise ValueError("판매등록번호는 필수입니다.")

        if sl_ord_seq is None or sl_ord_seq <= 0:
            raise ValueError("판매등록순번은 1 이상이어야 합니다.")

        if not insrl_no:
            raise ValueError("수불번호는 필수입니다.")

        if insrl_seq is None or insrl_seq <= 0:
            raise ValueError("수불순번은 1 이상이어야 합니다.")

        sql = text("""
            EXEC dbo.SP_INAUD_IGS_DELETE
                 @CHNL_CD    = :chnl_cd,
                 @SL_ORD_NO  = :sl_ord_no,
                 @SL_ORD_SEQ = :sl_ord_seq,
                 @INSRL_NO   = :insrl_no,
                 @INSRL_SEQ  = :insrl_seq
        """)

        try:
            result = db.execute(
                sql,
                {
                    "chnl_cd": chnl_cd,
                    "sl_ord_no": sl_ord_no,
                    "sl_ord_seq": sl_ord_seq,
                    "insrl_no": insrl_no,
                    "insrl_seq": insrl_seq,
                },
            )

            row = result.mappings().first()

            if row is None:
                raise RuntimeError("판매등록 내역 삭제 결과를 확인할 수 없습니다.")

            db.commit()

            return InaudIgsDeleteResponse(
                rtnCd=row.get("RTN_CD"),
                rtnMsg=row.get("RTN_MSG"),
                slOrdNo=row.get("SL_ORD_NO"),
                slOrdSeq=row.get("SL_ORD_SEQ"),
                insrlNo=row.get("INSRL_NO"),
                insrlSeq=row.get("INSRL_SEQ"),
            )

        except Exception:
            db.rollback()
            raise

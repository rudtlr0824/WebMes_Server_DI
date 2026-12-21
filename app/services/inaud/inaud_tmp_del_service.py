from decimal import Decimal

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.inaud.inaud_tmp_del_schema import (
    InaudTmpDeleteResponse,
)


class InaudTmpDeleteService:
    """
    발주 가입고 내역 삭제 서비스
    """

    @staticmethod
    def delete(
        *,
        db: Session,
        chnl_cd: str,
        inaud_tmp_no: str,
        inaud_tmp_seq: Decimal,
    ) -> InaudTmpDeleteResponse:
        """
        채널, 가입고번호 및 순번으로 가입고 내역 한 건을 삭제한다.
        """

        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        inaud_tmp_no = inaud_tmp_no.strip() if inaud_tmp_no else ""

        if not chnl_cd:
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")

        if not inaud_tmp_no:
            raise ValueError("가입고번호는 필수입니다.")

        if inaud_tmp_seq is None or inaud_tmp_seq <= 0:
            raise ValueError("가입고순번은 1 이상이어야 합니다.")

        sql = text("""
            EXEC dbo.SP_INAUD_TMP_DEL
                 @CHNL_CD       = :chnl_cd,
                 @INAUD_TMP_NO  = :inaud_tmp_no,
                 @INAUD_TMP_SEQ = :inaud_tmp_seq
        """)

        try:
            result = db.execute(
                sql,
                {
                    "chnl_cd": chnl_cd,
                    "inaud_tmp_no": inaud_tmp_no,
                    "inaud_tmp_seq": inaud_tmp_seq,
                },
            )

            row = result.mappings().first()

            if row is None:
                raise RuntimeError("발주 가입고 내역 삭제 결과를 확인할 수 없습니다.")

            db.commit()

            return InaudTmpDeleteResponse(
                rtnCd=row.get("RTN_CD"),
                rtnMsg=row.get("RTN_MSG"),
                inaudTmpNo=row.get("INAUD_TMP_NO"),
                inaudTmpSeq=row.get("INAUD_TMP_SEQ"),
            )

        except Exception:
            db.rollback()
            raise

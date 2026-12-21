from decimal import Decimal

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.qlt.qlt_tmp_bad_del_schema import (
    QltTmpBadDeleteResponse,
)


class QltTmpBadDeleteService:
    """
    수입검사 불량유형 삭제 서비스
    """

    @staticmethod
    def delete(
        *,
        db: Session,
        chnl_cd: str,
        insp_no: str,
        insp_seq: Decimal,
        bad_cd: str,
        gbn: str,
    ) -> QltTmpBadDeleteResponse:
        """
        검사번호, 순번, 불량코드, 구분을 기준으로 수입검사 불량유형 한 건을 삭제한다.
        """

        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        insp_no = insp_no.strip() if insp_no else ""
        bad_cd = bad_cd.strip() if bad_cd else ""
        gbn = gbn.strip() if gbn else ""

        if not chnl_cd:
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")

        if not insp_no:
            raise ValueError("검사번호는 필수입니다.")

        if insp_seq is None or insp_seq <= 0:
            raise ValueError("검사순번은 1 이상이어야 합니다.")

        if not bad_cd:
            raise ValueError("불량코드는 필수입니다.")

        if not gbn:
            raise ValueError("구분은 필수입니다.")

        sql = text("""
            EXEC dbo.SP_QLT_TMP_BAD_DELETE
                 @CHNL_CD  = :chnl_cd,
                 @INSP_NO  = :insp_no,
                 @INSP_SEQ = :insp_seq,
                 @BAD_CD   = :bad_cd,
                 @GBN      = :gbn
        """)

        try:
            result = db.execute(
                sql,
                {
                    "chnl_cd": chnl_cd,
                    "insp_no": insp_no,
                    "insp_seq": insp_seq,
                    "bad_cd": bad_cd,
                    "gbn": gbn,
                },
            )

            row = result.mappings().first()

            if row is None:
                raise RuntimeError("수입검사 불량유형 삭제 결과를 확인할 수 없습니다.")

            db.commit()

            return QltTmpBadDeleteResponse(
                rtnCd=row.get("RTN_CD"),
                rtnMsg=row.get("RTN_MSG"),
                inspNo=row.get("INSP_NO"),
                inspSeq=row.get("INSP_SEQ"),
                badCd=row.get("BAD_CD"),
                gbn=row.get("GBN"),
            )

        except Exception:
            db.rollback()
            raise

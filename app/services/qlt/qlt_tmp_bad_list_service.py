from decimal import Decimal

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.qlt.qlt_tmp_bad_list_schema import (
    QltTmpBadListItem,
    QltTmpBadListResponse,
)


class QltTmpBadListService:
    """
    수입검사 불량유형 목록 조회 서비스
    """

    @staticmethod
    def get_list(
        *,
        db: Session,
        chnl_cd: str,
        insp_no: str,
        insp_seq: Decimal,
        gbn: str,
    ) -> QltTmpBadListResponse:
        """
        검사번호, 순번, 구분을 기준으로 수입검사 불량유형 목록을 조회한다.
        """

        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        insp_no = insp_no.strip() if insp_no else ""
        gbn = gbn.strip() if gbn else ""

        if not chnl_cd:
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")

        if not insp_no:
            raise ValueError("검사번호는 필수입니다.")

        if insp_seq is None or insp_seq <= 0:
            raise ValueError("검사순번은 1 이상이어야 합니다.")

        if not gbn:
            raise ValueError("구분은 필수입니다.")

        sql = text("""
            EXEC dbo.SP_QLT_TMP_BAD_LIST
                 @CHNL_CD  = :chnl_cd,
                 @INSP_NO  = :insp_no,
                 @INSP_SEQ = :insp_seq,
                 @GBN      = :gbn
        """)

        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "insp_no": insp_no,
                "insp_seq": insp_seq,
                "gbn": gbn,
            },
        )

        rows = result.mappings().all()

        data = [
            QltTmpBadListItem(
                chnlCd=row.get("CHNL_CD"),
                badCd=row.get("BAD_CD"),
                badNm=row.get("BAD_NM"),
                itmQty=row.get("ITM_QTY"),
                itmBadRmk=row.get("ITM_BAD_RMK"),
                gbn=row.get("GBN"),
            )
            for row in rows
        ]

        return QltTmpBadListResponse(
            rtnCd="OK",
            rtnMsg="조회 완료",
            data=data,
        )

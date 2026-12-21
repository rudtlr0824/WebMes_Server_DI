from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.inaud.inaud_stk_list_schema import (
    InaudStkListItem,
    InaudStkListResponse,
)


class InaudStkListService:
    """
    현재고현황 조회 서비스
    """

    @staticmethod
    def _empty_to_none(value: str | None) -> str | None:
        """
        빈 문자열과 문자열 형태의 null을 None으로 변환한다.
        """

        if value is None:
            return None

        value = value.strip()

        if value == "" or value.lower() in ("null", "none", "undefined"):
            return None

        return value

    @staticmethod
    def get_list(
        *,
        db: Session,
        chnl_cd: str,
        loc_cd: str | None = None,
        itm_grp_clss_cd: str | None = None,
        chk: str = "N",
    ) -> InaudStkListResponse:
        """
        로그인 채널과 선택 조건을 기준으로 품목별 현재고를 조회한다.
        """

        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        loc_cd = InaudStkListService._empty_to_none(loc_cd)
        itm_grp_clss_cd = InaudStkListService._empty_to_none(itm_grp_clss_cd)
        chk = chk.strip().upper() if chk else "N"

        if not chnl_cd:
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")

        if chk not in ("N", "Y"):
            raise ValueError("0재고 포함 여부는 N 또는 Y만 사용할 수 있습니다.")

        sql = text("""
            EXEC dbo.SP_INAUD_STK_LIST
                 @CHNL_CD         = :chnl_cd,
                 @LOC_CD          = :loc_cd,
                 @ITM_GRP_CLSS_CD = :itm_grp_clss_cd,
                 @CHK             = :chk
        """)

        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "loc_cd": loc_cd,
                "itm_grp_clss_cd": itm_grp_clss_cd,
                "chk": chk,
            },
        )

        rows = result.mappings().all()

        data = [
            InaudStkListItem(
                rn=row.get("RN"),
                itmCd=row.get("ITM_CD"),
                itmNm=row.get("ITM_NM"),
                itmSzNm=row.get("ITM_SZ_NM"),
                itmQty=row.get("ITM_QTY"),
            )
            for row in rows
        ]

        return InaudStkListResponse(
            rtnCd="OK",
            rtnMsg="조회 완료",
            data=data,
        )

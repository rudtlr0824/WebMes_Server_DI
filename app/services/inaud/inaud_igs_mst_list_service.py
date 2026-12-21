from datetime import date

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.inaud.inaud_igs_mst_list_schema import (
    InaudIgsMstListItem,
    InaudIgsMstListResponse,
)


class InaudIgsMstListService:
    """
    판매등록 마스터 목록 조회 서비스
    """

    @staticmethod
    def get_list(
        *,
        db: Session,
        chnl_cd: str,
        fm_dt: date,
        to_dt: date,
        co_no: str | None = None,
    ) -> InaudIgsMstListResponse:
        """
        조회기간 및 거래처를 기준으로 판매등록 가능한 수주를 조회한다.
        """

        chnl_cd = chnl_cd.strip() if chnl_cd else ""

        if co_no is not None:
            co_no = co_no.strip()

            if co_no == "" or co_no.lower() in ("null", "none", "undefined"):
                co_no = None

        if not chnl_cd:
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")

        if fm_dt is None:
            raise ValueError("조회 시작일은 필수입니다.")

        if to_dt is None:
            raise ValueError("조회 종료일은 필수입니다.")

        if fm_dt > to_dt:
            raise ValueError("조회 시작일은 종료일보다 클 수 없습니다.")

        sql = text("""
            EXEC dbo.SP_INAUD_IGS_MST_LIST
                 @CHNL_CD = :chnl_cd,
                 @FM_DT   = :fm_dt,
                 @TO_DT   = :to_dt,
                 @CO_NO   = :co_no
        """)

        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "fm_dt": fm_dt.isoformat(),
                "to_dt": to_dt.isoformat(),
                "co_no": co_no,
            },
        )

        rows = result.mappings().all()

        data = [
            InaudIgsMstListItem(
                rn=row.get("RN"),
                slCoCd=row.get("SL_CO_CD"),
                coNm=row.get("CO_NM"),
                slRlseNo=row.get("SL_RLSE_NO"),
                slRlseDt=row.get("SL_RLSE_DT"),
                dueFxDt=row.get("DUE_FX_DT"),
                chnlCd=row.get("CHNL_CD"),
            )
            for row in rows
        ]

        return InaudIgsMstListResponse(
            rtnCd="OK",
            rtnMsg="조회 완료",
            data=data,
        )

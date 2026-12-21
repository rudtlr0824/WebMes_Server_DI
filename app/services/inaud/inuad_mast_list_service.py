from datetime import date, datetime
from typing import Any

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.inaud.inuad_mast_list_schema import (
    InaudMastListItem,
    InaudMastListResponse,
)


class InaudMastListService:
    """
    품목 입출고 마스터 목록 조회 서비스
    """

    @staticmethod
    def _datetime_to_string(
        value: Any,
    ) -> Any:
        """
        DB에서 datetime 형식으로 반환된 값을
        문자열로 변환한다.
        """

        if isinstance(value, datetime):
            return value.strftime(
                "%Y-%m-%d %H:%M:%S.%f"
            )[:-3]

        return value


    @staticmethod
    def get_list(
        *,
        db: Session,
        chnl_cd: str,
        fm_dt: date,
        to_dt: date,
        io_cd: str,
        co_cd: str | None = None,
    ) -> InaudMastListResponse:
        """
        품목 입출고 마스터 목록을 조회한다.

        io_cd:
            I : 품목입고
            O : 품목출고
        """

        # 채널코드 앞뒤 공백 제거
        chnl_cd = chnl_cd.strip() if chnl_cd else ""

        # 입출고 구분코드는 대문자로 통일한다.
        io_cd = io_cd.strip().upper() if io_cd else ""

        # 프론트에서 문자열 null 등이 넘어오면
        # 실제 Python None으로 변경한다.
        if co_cd is not None:
            co_cd = co_cd.strip()

            if (
                co_cd == ""
                or co_cd.lower() in (
                    "null",
                    "none",
                    "undefined",
                )
            ):
                co_cd = None

        # 필수 파라미터 검증
        if not chnl_cd:
            raise ValueError("채널코드는 필수입니다.")

        if fm_dt is None:
            raise ValueError("조회 시작일은 필수입니다.")

        if to_dt is None:
            raise ValueError("조회 종료일은 필수입니다.")

        if fm_dt > to_dt:
            raise ValueError(
                "조회 시작일은 종료일보다 클 수 없습니다."
            )

        # 입출고 구분코드 검증
        if io_cd not in ("I", "O"):
            raise ValueError(
                "입출고 구분코드는 I 또는 O만 입력할 수 있습니다."
            )

        # 저장 프로시저 호출
        sql = text("""
            EXEC dbo.SP_INAUD_MAST_LIST
                 @CHNL_CD = :chnl_cd,
                 @FM_DT   = :fm_dt,
                 @TO_DT   = :to_dt,
                 @IO_CD   = :io_cd,
                 @CO_CD   = :co_cd
        """)

        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "fm_dt": fm_dt,
                "to_dt": to_dt,
                "io_cd": io_cd,
                "co_cd": co_cd,
            },
        )

        # 컬럼명을 기준으로 조회할 수 있도록
        # Mapping 형태로 변환한다.
        rows = result.mappings().all()

        data: list[InaudMastListItem] = []

        for row in rows:
            data.append(
                InaudMastListItem(
                    chnlCd=row.get("CHNL_CD"),
                    yrmon=row.get("YRMON"),
                    insrlNm=row.get("INSRL_NM"),
                    insrlNo=row.get("INSRL_NO"),
                    inaudDt=row.get("INAUD_DT"),

                    ordTpCd=row.get("ORD_TP_CD"),

                    rqstEmpeId=row.get("RQST_EMPE_ID"),
                    rqstEmpeNm=row.get("RQST_EMPE_NM"),

                    ioCd=row.get("IO_CD"),

                    creDt=(
                        InaudMastListService
                        ._datetime_to_string(
                            row.get("CRE_DT")
                        )
                    ),

                    updDt=(
                        InaudMastListService
                        ._datetime_to_string(
                            row.get("UPD_DT")
                        )
                    ),

                    areaCd=row.get("AREA_CD"),
                    areaNm=row.get("AREA_NM"),

                    coCd=row.get("CO_CD"),
                    coNm=row.get("CO_NM"),

                    clzFlg=row.get("CLZ_FLG"),

                    inaudClzDt=(
                        InaudMastListService
                        ._datetime_to_string(
                            row.get("INAUD_CLZ_DT")
                        )
                    ),

                    inaudRmk=row.get("INAUD_RMK"),
                    inaudOrgNo=row.get("INAUD_ORG_NO"),

                    lotNo=row.get("LOT_NO"),
                    nxtMonCd=row.get("NXT_MON_CD"),
                )
            )

        return InaudMastListResponse(
            rtnCd="OK",
            rtnMsg="조회 완료",
            data=data,
        )
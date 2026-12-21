from sqlalchemy.orm import Session
from sqlalchemy import text
from fastapi import HTTPException

from app.schemas.sys.notice_dtl_schema import (
    NoticeDetailItem,
    NoticeDetailResponse,
)
from app.services.sys.ntc_file_service import NtcFileService


class NoticeDtlService:
    """
    공지사항 상세 Service
    - 채널/유형/번호/순번 기준 조회
    """

    @staticmethod
    def resolve_notice_type(*, db: Session, chnl_cd: str, ntc_no: int,
                            ntc_cd: str | None = None) -> str:
        # IDENTITY만으로 전역 유일성을 가정하지 않는다. 실제 PK는
        # (NTC_NO, NTC_SEQ, NTC_CD, CHNL_CD)이다.
        rows = db.execute(text("""
            SELECT NTC_CD FROM dbo.TB_SYS_NTC
            WHERE CHNL_CD = :chnl_cd AND NTC_NO = :ntc_no AND NTC_SEQ = 1
        """), {'chnl_cd': chnl_cd, 'ntc_no': ntc_no}).fetchall()
        if ntc_cd is not None:
            rows = [row for row in rows if row.NTC_CD == ntc_cd]
        if not rows:
            raise HTTPException(status_code=404, detail='게시글을 찾을 수 없습니다.')
        if len(rows) != 1:
            raise HTTPException(status_code=409, detail='게시글 번호가 중복됩니다. ntcCd를 지정하세요.')
        if rows[0].NTC_CD not in ('A', 'C'):
            raise HTTPException(status_code=404, detail='게시글을 찾을 수 없습니다.')
        return rows[0].NTC_CD

    @staticmethod
    def get_notice_detail(
        *,
        db: Session,
        chnl_cd: str,
        ntc_no: int,
        ntc_cd: str | None = None,
    ) -> NoticeDetailResponse:
        """
        공지사항 상세 조회
        :param db: DB Session
        :param chnl_cd: 채널 코드 (JWT에서 추출)
        :param ntc_no: 공지사항 PK
        """

        ntc_cd = NoticeDtlService.resolve_notice_type(
            db=db, chnl_cd=chnl_cd, ntc_no=ntc_no, ntc_cd=ntc_cd)
        sql = text("""
            EXEC dbo.SP_SYS_NTC_DETAIL
                 @CHNL_CD = :chnl_cd,
                 @NTC_NO  = :ntc_no,
                 @NTC_CD  = :ntc_cd
        """)

        row = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "ntc_no": ntc_no,
                "ntc_cd": ntc_cd,
            }
        ).fetchone()

        # 조회 결과 없음
        if not row:
            return NoticeDetailResponse(
                rtnCd="NO_DATA",
                rtnMsg="조회된 공지사항이 없습니다.",
                data=None,
            )

        # 결과 매핑
        has_file = bool(row.HAS_FILE)
        data = NoticeDetailItem(
            creUsrNm=row.CRE_USR_NM,
            creDt=row.CRE_DT,
            updDt=row.UPD_DT,
            subjDesc=row.SUBJ_DESC,
            hasFile=has_file,
            fileNm=row.FILE_NM if has_file else None,
            downloadUrl=(
                f"/sys/notice/{ntc_no}/download?ntcCd={ntc_cd}" if has_file else None
            ),
        )

        return NoticeDetailResponse(
            rtnCd="OK",
            rtnMsg="조회 성공",
            data=data,
        )

    @staticmethod
    def download_notice_file(
        *,
        db: Session,
        chnl_cd: str,
        ntc_no: int,
        ntc_cd: str | None = None,
    ):
        return NtcFileService.download(
            db=db,
            chnl_cd=chnl_cd,
            ntc_cd=NoticeDtlService.resolve_notice_type(
                db=db, chnl_cd=chnl_cd, ntc_no=ntc_no, ntc_cd=ntc_cd),
            ntc_no=ntc_no,
        )

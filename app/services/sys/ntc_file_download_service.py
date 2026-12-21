import re
import unicodedata
from urllib.parse import quote

from fastapi import HTTPException, Response, status
from sqlalchemy import text
from sqlalchemy.orm import Session


class NtcFileDownloadService:

    @staticmethod
    def download(
        *,
        db: Session,
        chnl_cd: str,
        ntc_cd: str,
        ntc_no: int | str,
        ntc_seq: int = 1,
    ) -> Response:
        row = db.execute(
            text("""
                EXEC dbo.SP_SYS_NTC_FILE_DOWNLOAD
                     @CHNL_CD = :chnl_cd,
                     @NTC_CD  = :ntc_cd,
                     @NTC_NO  = :ntc_no,
                     @NTC_SEQ = :ntc_seq
            """),
            {
                "chnl_cd": chnl_cd,
                "ntc_cd": ntc_cd,
                "ntc_no": ntc_no,
                "ntc_seq": ntc_seq,
            },
        ).fetchone()

        if (
            not row
            or not row.NTC_FILE
        ):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="첨부파일을 찾을 수 없습니다.",
            )

        file_name = NtcFileDownloadService._safe_file_name(
            row.FILE_NM or "download"
        )
        ascii_name = NtcFileDownloadService._ascii_fallback(file_name)
        encoded_name = quote(file_name, safe="")

        return Response(
            content=bytes(row.NTC_FILE),
            media_type="application/octet-stream",
            headers={
                "Content-Disposition": (
                    f'attachment; filename="{ascii_name}"; '
                    f"filename*=UTF-8''{encoded_name}"
                ),
                "X-Content-Type-Options": "nosniff",
            },
        )

    @staticmethod
    def _safe_file_name(file_name: str) -> str:
        name = re.split(r"[\\/]", file_name)[-1]
        name = "".join(
            character
            for character in name
            if ord(character) >= 32 and ord(character) != 127
        ).strip(" .")
        return name or "download"

    @staticmethod
    def _ascii_fallback(file_name: str) -> str:
        name = unicodedata.normalize("NFKD", file_name)
        name = name.encode("ascii", "ignore").decode("ascii")
        name = re.sub(r"[^A-Za-z0-9._-]", "_", name).strip(" .")
        return name or "download"

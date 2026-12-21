import asyncio
from types import SimpleNamespace
import unittest

from fastapi import HTTPException

from app.services.sys.ntc_file_download_service import NtcFileDownloadService
from app.services.sys.ntc_file_service import NtcFileService


class FakeResult:
    def __init__(self, row):
        self.row = row

    def fetchone(self):
        return self.row


class FakeDb:
    def __init__(self, row):
        self.row = row
        self.params = None
        self.committed = False
        self.rolled_back = False

    def execute(self, _sql, params):
        self.params = params
        return FakeResult(self.row)

    def commit(self):
        self.committed = True

    def rollback(self):
        self.rolled_back = True


class FakeUploadFile:
    def __init__(self, filename, content):
        self.filename = filename
        self.content = content

    async def read(self):
        return self.content


class NtcFileServiceTests(unittest.TestCase):
    def test_save_uses_server_side_channel_type_and_sequence(self):
        db = FakeDb(SimpleNamespace(AFFECTED_ROWS=1))

        response = asyncio.run(
            NtcFileService.save(
                db=db,
                chnl_cd="channel-a",
                ntc_cd="A",
                ntc_no=12,
                upload_file=FakeUploadFile("../notice.txt", b"content"),
                upd_usr_id="user-a",
            )
        )

        self.assertEqual(response.rtnCd, "OK")
        self.assertEqual(db.params["chnl_cd"], "channel-a")
        self.assertEqual(db.params["ntc_cd"], "A")
        self.assertEqual(db.params["ntc_seq"], 1)
        self.assertEqual(db.params["file_nm"], "notice.txt")
        self.assertTrue(db.committed)

    def test_save_rejects_empty_file_without_db_change(self):
        db = FakeDb(SimpleNamespace(AFFECTED_ROWS=1))

        with self.assertRaises(HTTPException) as raised:
            asyncio.run(
                NtcFileService.save(
                    db=db,
                    chnl_cd="channel-a",
                    ntc_cd="A",
                    ntc_no=12,
                    upload_file=FakeUploadFile("notice.txt", b""),
                    upd_usr_id="user-a",
                )
            )

        self.assertEqual(raised.exception.status_code, 400)
        self.assertIsNone(db.params)

    def test_delete_rolls_back_when_file_does_not_exist(self):
        db = FakeDb(SimpleNamespace(AFFECTED_ROWS=0))

        with self.assertRaises(HTTPException) as raised:
            NtcFileService.delete(
                db=db,
                chnl_cd="channel-a",
                ntc_cd="B",
                ntc_no=34,
                upd_usr_id="user-a",
            )

        self.assertEqual(raised.exception.status_code, 404)
        self.assertTrue(db.rolled_back)
        self.assertFalse(db.committed)

    def test_download_supports_legacy_binary_without_file_name(self):
        db = FakeDb(SimpleNamespace(FILE_NM=None, NTC_FILE=b"content"))

        response = NtcFileDownloadService.download(
            db=db,
            chnl_cd="channel-a",
            ntc_cd="B",
            ntc_no=34,
        )

        self.assertEqual(response.body, b"content")
        self.assertIn('filename="download"', response.headers["content-disposition"])
        self.assertEqual(db.params["ntc_seq"], 1)

    def test_download_returns_original_unicode_file_name(self):
        db = FakeDb(SimpleNamespace(FILE_NM="원본파일.txt", NTC_FILE=b"content"))

        response = NtcFileDownloadService.download(
            db=db,
            chnl_cd="channel-a",
            ntc_cd="A",
            ntc_no=12,
        )

        disposition = response.headers["content-disposition"]
        self.assertIn("filename*=UTF-8''", disposition)
        self.assertIn("%EC%9B%90%EB%B3%B8%ED%8C%8C%EC%9D%BC.txt", disposition)

    def test_download_rejects_missing_file_data(self):
        db = FakeDb(SimpleNamespace(FILE_NM="empty.txt", NTC_FILE=None))

        with self.assertRaises(HTTPException) as raised:
            NtcFileDownloadService.download(
                db=db,
                chnl_cd="channel-a",
                ntc_cd="A",
                ntc_no=12,
            )

        self.assertEqual(raised.exception.status_code, 404)


if __name__ == "__main__":
    unittest.main()

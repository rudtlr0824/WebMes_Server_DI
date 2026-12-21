from types import SimpleNamespace
import unittest
from unittest.mock import Mock
from fastapi import FastAPI
from fastapi.testclient import TestClient
from app.routers.cd.bom_upd_router import router
from app.db.session import get_db
from app.core.dependencies import get_current_user


class BomUpdateTests(unittest.TestCase):
    def setUp(self):
        self.db = Mock()
        self.db.execute.return_value.fetchone.return_value = SimpleNamespace(RESULT=1, MESSAGE="ok")
        app = FastAPI()
        app.include_router(router)
        app.dependency_overrides[get_db] = lambda: self.db
        app.dependency_overrides[get_current_user] = lambda: {"chnlCd": "SESSION", "usrId": "USER"}
        self.client = TestClient(app, raise_server_exceptions=False)
        self.payload = {"assyCd": "A", "cmpoCd": "OLD", "assySeq": 1, "inpQty": 2, "routCd": "R"}

    def tearDown(self):
        self.client.close()

    def send(self, **fields):
        return self.client.put("/cd/bom", json={**self.payload, **fields})

    def test_omitted(self):
        self.assertEqual(self.send().json(), {"result": 1, "message": "ok"})
        self.assertIsNone(self.db.execute.call_args.args[1]["new_cmpo_cd"])

    def test_null(self):
        self.assertEqual(self.send(newCmpoCd=None).status_code, 200)
        self.assertIsNone(self.db.execute.call_args.args[1]["new_cmpo_cd"])

    def test_same(self):
        self.assertEqual(self.send(newCmpoCd="OLD").status_code, 200)
        self.assertEqual(self.db.execute.call_args.args[1]["new_cmpo_cd"], "OLD")

    def test_changed_mapping_and_session(self):
        self.assertEqual(self.send(newCmpoCd="NEW", chnlCd="FORGED").status_code, 200)
        sql, params = self.db.execute.call_args.args
        self.assertIn("@NEW_CMPO_CD = :new_cmpo_cd", str(sql))
        self.assertEqual([params[k] for k in ["chnl_cd", "login_usr_id", "cmpo_cd", "new_cmpo_cd", "assy_seq", "inp_qty"]], ["SESSION", "USER", "OLD", "NEW", 1, 2])
        self.db.commit.assert_called_once()

    def test_blank(self):
        for value in ["", " ", "\t\r\n", "\u3000"]:
            with self.subTest(value=value):
                self.assertEqual(self.send(newCmpoCd=value).status_code, 422)
        self.db.execute.assert_not_called()

    def test_too_long(self):
        self.assertEqual(self.send(newCmpoCd="X" * 51).status_code, 422)

    def test_not_found(self):
        self.db.execute.return_value.fetchone.return_value = SimpleNamespace(RESULT=-1, MESSAGE="missing")
        self.assertEqual(self.send().json(), {"result": -1, "message": "missing"})
        self.db.commit.assert_not_called()
        self.db.rollback.assert_called_once()

    def test_db_error_rolls_back(self):
        self.db.execute.side_effect = RuntimeError("trigger or duplicate key")
        self.assertEqual(self.send(newCmpoCd="NEW").status_code, 500)
        self.db.commit.assert_not_called()
        self.db.rollback.assert_called_once()

    def test_commit_error_rolls_back(self):
        self.db.commit.side_effect = RuntimeError("commit failed")
        self.assertEqual(self.send().status_code, 500)
        self.db.rollback.assert_called_once()

    def test_no_result(self):
        self.db.execute.return_value.fetchone.return_value = None
        self.assertEqual(self.send().status_code, 500)
        self.db.commit.assert_not_called()
        self.db.rollback.assert_called_once()

    def test_swagger(self):
        schema = self.client.get("/openapi.json").json()["components"]["schemas"]["BomUpdateRequest"]
        self.assertNotIn("newCmpoCd", schema["required"])
        self.assertEqual(schema["example"]["cmpoCd"], "PART-001")
        self.assertEqual(schema["example"]["newCmpoCd"], "PART-002")
        self.assertIn("description", schema["properties"]["newCmpoCd"])

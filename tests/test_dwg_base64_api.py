"""Drawing JSON contracts against real routers/services and an in-memory DBAPI double.

No production database connection or write is made by these tests.
"""
import base64
import copy
import importlib
import re
import unittest
from types import SimpleNamespace

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.dependencies import get_current_user
from app.db.session import get_db


FAMILIES = (
    dict(stem="dwg_itm_dwg_dtl", prefix="dwg", key="itm_cd", seq="itm_dwg_seq",
         path="/dwg/itm/dwg/dtl", table="TB_CD_ITM_DWG_RVIS", column="ITM_CD"),
    dict(stem="dwg_itm_sop", prefix="wrk_doc", key="itm_cd", seq="itm_wrk_doc_seq",
         path="/dwg/itm/sop", table="TB_CD_ITM_WRK_DOC_RVIS", column="ITM_CD"),
    dict(stem="dwg_mold_dwg", prefix="mold", key="mold_no", seq="itm_mold_seq",
         path="/dwg/mold/dwg", table="TB_CD_ITM_MOLD_RVIS", column="MOLD_CD"),
    dict(stem="dwg_eq_dwg", prefix="eq", key="prod_eq_no", seq="itm_eq_seq",
         path="/dwg/eq/dwg", table="TB_CD_ITM_EQ_RVIS", column="EQ_CD"),
)
FILES = {
    "pdf": b"%PDF-1.4\n%\xff\xfe\x00\x80\n%%EOF\n",
    "png": base64.b64decode(
        "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+j6VQAAAAASUVORK5CYII="),
    "dwg": b"AC1032\x00\xff\xfe\x80" + bytes(range(256)),
}


class DrawingDb:
    """Record actual procedure bindings and expose them to subsequent list calls."""

    def __init__(self, family):
        self.family = family
        self.rows = {}
        self.calls = []
        self.commits = 0
        self.rollbacks = 0
        self.closed_cursors = 0
        self.fail_update = False

    def connection(self):
        return SimpleNamespace(connection=self)

    def cursor(self):
        return DrawingCursor(self)

    def commit(self):
        self.commits += 1

    def rollback(self):
        self.rollbacks += 1


class DrawingCursor:
    def __init__(self, db):
        self.db = db
        self.description = None
        self.results = []

    def _result(self, rows):
        keys = list(rows[0]) if rows else []
        self.description = [(key,) for key in keys]
        self.results = [tuple(row[key] for key in keys) for row in rows]

    def execute(self, sql, params):
        self.db.calls.append((sql, tuple(params)))
        f = self.db.family
        p = f["prefix"].upper()
        if sql.lstrip().startswith("SELECT"):
            assert "WITH (UPDLOCK, HOLDLOCK)" in sql
            assert "dbo." + f["table"] in sql
            assert f"CHNL_CD = ? AND {f['column']} = ? AND {f['seq'].upper()} = ?" in sql
            row = self.db.rows.get(tuple(params))
            names = [p + suffix for suffix in ("_NM", "_FILE", "_FILE_NM", "_RMK")] + ["DELT_FLG"]
            self._result([{name: row[name] for name in names}] if row else [])
            return self

        names = re.findall(r"@(\w+)\s*=\s*\?", sql)
        assert len(names) == len(params)
        bound = dict(zip(names, params))
        proc = re.search(r"EXEC dbo\.(\w+)", sql)[1]
        chnl = bound["CHNL_CD"]
        key_name = "MOLD_NO" if f["prefix"] == "mold" else f["key"].upper()
        key = bound[key_name]
        if proc.endswith("_LIST"):
            rows = []
            for (channel, code, _), row in self.db.rows.items():
                if channel == chnl and (key is None or code == key) and row["DELT_FLG"] == "N":
                    item = {k: v for k, v in row.items() if k not in ("DELT_FLG", "UPD_USR_ID")}
                    item["RN"] = len(rows) + 1
                    rows.append(item)
            self._result(rows)
            return self

        seq_name = f["seq"].upper()
        seq = bound.get(seq_name, 1)
        row_key = (chnl, key, seq)
        response_key = "MOLD_CD" if p == "MOLD" else f["key"].upper()
        if proc.endswith("_DEL"):
            self.db.rows.pop(row_key, None)
        else:
            if proc.endswith("_UPD") and self.db.fail_update:
                raise RuntimeError("simulated procedure error")
            row = self.db.rows.get(row_key, {}).copy()
            row.update({name: bound[name] for name in (
                p + "_NM", p + "_FILE", p + "_FILE_NM", p + "_RMK", "DELT_FLG", "UPD_USR_ID")})
            row.update(CHNL_CD=chnl, **{response_key: key, seq_name: seq})
            if "CRE_USR_ID" in bound:
                row["CRE_USR_ID"] = bound["CRE_USR_ID"]
            self.db.rows[row_key] = row
        self._result([dict(RTN_CD="00", RTN_MSG="SUCCESS", **{response_key: key, seq_name: seq})])
        return self

    def fetchall(self):
        rows, self.results = self.results, []
        return rows

    def fetchone(self):
        return self.results.pop(0) if self.results else None

    def nextset(self):
        return False

    def close(self):
        self.db.closed_cursors += 1


class DrawingBase64ApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = FastAPI()
        for family in FAMILIES:
            for action in ("ins", "upd", "list", "del"):
                module = importlib.import_module(f"app.routers.dwg.{family['stem']}_{action}_router")
                cls.app.include_router(module.router)

    def setUp(self):
        self.app.dependency_overrides[get_db] = lambda: self.db
        self.app.dependency_overrides[get_current_user] = lambda: {
            "chnlCd": "channel-a", "usrId": "user-a"}
        self.client = TestClient(self.app)
        self.addCleanup(self.client.close)
        self.addCleanup(self.app.dependency_overrides.clear)

    def setup_family(self, f, content=b"old\x00\xff"):
        self.db = DrawingDb(f)
        self.body = {f["key"]: "code", f["prefix"] + "_nm": "도면",
                     f["prefix"] + "_file_nm": "sample.pdf",
                     f["prefix"] + "_rmk": "비고",
                     f["prefix"] + "_file": base64.b64encode(content).decode("ascii")}
        self.target = {f["key"]: "code", f["seq"]: 1}

    def create(self, f):
        response = self.client.post(f["path"] + "/create", json=self.body)
        self.assertEqual(response.status_code, 200, response.text)
        return response

    def list(self, f):
        response = self.client.get(f["path"] + "/list", params={f["key"]: "code"})
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    def test_binary_post_get_roundtrip_and_server_identity(self):
        for f in FAMILIES:
            for ext, content in FILES.items():
                with self.subTest(family=f["prefix"], extension=ext):
                    self.setup_family(f, content)
                    self.body.update(chnl_cd="attacker", cre_usr_id="attacker", upd_usr_id="attacker")
                    self.create(f)
                    row = self.db.rows[("channel-a", "code", 1)]
                    self.assertEqual(row[f["prefix"].upper() + "_FILE"], content)
                    self.assertEqual(row["CRE_USR_ID"], "user-a")
                    self.assertEqual(row["UPD_USR_ID"], "user-a")
                    result = self.list(f)
                    self.assertEqual(result["count"], 1)
                    encoded = result["items"][0][f["prefix"] + "_file"]
                    self.assertEqual(base64.b64decode(encoded, validate=True), content)
                    self.assertEqual(self.db.commits, 1)

    def test_invalid_base64_rejected_before_any_database_call(self):
        invalid = ("not base64!", "SGVsbG8", "SGV sbG8=", "data:application/pdf;base64,SGVsbG8=", "도면", "AAAA=", "Zh==")
        for f in FAMILIES:
            for method, suffix in (("POST", "/create"), ("PUT", "/update")):
                for value in invalid:
                    with self.subTest(family=f["prefix"], method=method, value=value):
                        self.setup_family(f)
                        body = dict(self.body, **{f["prefix"] + "_file": value})
                        if method == "PUT":
                            body.update(self.target)
                        r = self.client.request(method, f["path"] + suffix, json=body)
                        self.assertEqual(r.status_code, 422, r.text)
                        self.assertIn(f["prefix"] + "_file", r.json()["detail"])
                        self.assertEqual(self.db.calls, [])
                        self.assertEqual(self.db.commits, 0)

    def test_put_omitted_fields_preserve_file_metadata_and_deleted_flag(self):
        for f in FAMILIES:
            with self.subTest(family=f["prefix"]):
                self.setup_family(f)
                self.create(f)
                before = copy.deepcopy(self.db.rows)
                r = self.client.put(f["path"] + "/update", json=self.target)
                self.assertEqual(r.status_code, 200, r.text)
                self.assertEqual(self.db.rows, before)
                # Default delt_flg=N must not resurrect an omitted existing Y.
                self.db.rows[("channel-a", "code", 1)]["DELT_FLG"] = "Y"
                r = self.client.put(f["path"] + "/update", json=self.target)
                self.assertEqual(r.status_code, 200, r.text)
                self.assertEqual(self.db.rows[("channel-a", "code", 1)]["DELT_FLG"], "Y")
                self.assertEqual(self.db.closed_cursors, 2)

    def test_put_replace_file_and_rename_independently(self):
        for f in FAMILIES:
            with self.subTest(family=f["prefix"]):
                self.setup_family(f)
                self.create(f)
                file_field = f["prefix"] + "_file"
                encoded = base64.b64encode(FILES["dwg"]).decode("ascii")
                r = self.client.put(f["path"] + "/update", json=dict(self.target, **{file_field: encoded}))
                self.assertEqual(r.status_code, 200, r.text)
                item = self.list(f)["items"][0]
                self.assertEqual(item[file_field], encoded)
                self.assertEqual(item[file_field + "_nm"], "sample.pdf")
                r = self.client.put(f["path"] + "/update", json=dict(self.target, **{file_field + "_nm": "new.dwg"}))
                self.assertEqual(r.status_code, 200, r.text)
                item = self.list(f)["items"][0]
                self.assertEqual(item[file_field], encoded)
                self.assertEqual(item[file_field + "_nm"], "new.dwg")

    def test_put_null_is_not_an_implicit_delete_or_metadata_clear(self):
        for f in FAMILIES:
            for field in [f["prefix"] + suffix for suffix in ("_file", "_file_nm", "_nm", "_rmk")] + ["delt_flg"]:
                with self.subTest(family=f["prefix"], field=field):
                    self.setup_family(f)
                    r = self.client.put(f["path"] + "/update", json=dict(self.target, **{field: None}))
                    self.assertEqual(r.status_code, 422, r.text)
                    self.assertEqual(self.db.calls, [])

    def test_put_updates_metadata_without_replacing_existing_file(self):
        for f in FAMILIES:
            with self.subTest(family=f["prefix"]):
                self.setup_family(f)
                self.create(f)
                body = dict(self.target, **{f["prefix"] + "_nm": "수정 도면",
                                           f["prefix"] + "_rmk": "", "delt_flg": "Y"})
                r = self.client.put(f["path"] + "/update", json=body)
                self.assertEqual(r.status_code, 200, r.text)
                row = self.db.rows[("channel-a", "code", 1)]
                self.assertEqual(row[f["prefix"].upper() + "_FILE"], b"old\x00\xff")
                self.assertEqual(row[f["prefix"].upper() + "_NM"], "수정 도면")
                self.assertEqual(row[f["prefix"].upper() + "_RMK"], "")
                self.assertEqual(row["DELT_FLG"], "Y")
                self.assertEqual(self.list(f), {"items": [], "count": 0})

    def test_post_file_omission_and_put_preserve_legacy_null_metadata(self):
        for f in FAMILIES:
            with self.subTest(family=f["prefix"]):
                self.setup_family(f)
                del self.body[f["prefix"] + "_file"]
                if f["prefix"] != "mold":
                    del self.body[f["prefix"] + "_rmk"]
                self.create(f)
                r = self.client.put(f["path"] + "/update", json=self.target)
                self.assertEqual(r.status_code, 200, r.text)
                item = self.list(f)["items"][0]
                self.assertIsNone(item[f["prefix"] + "_file"])
                if f["prefix"] != "mold":
                    self.assertIsNone(item[f["prefix"] + "_rmk"])

    def test_create_not_null_metadata_is_validated_before_database_access(self):
        for f, fields in ((FAMILIES[0], ["dwg_nm"]),
                          (FAMILIES[2], ["mold_nm", "mold_rmk", "delt_flg"])):
            for field in fields:
                for omitted in (True, False):
                    if field == "delt_flg" and omitted:
                        continue  # The existing default N satisfies NOT NULL.
                    with self.subTest(family=f["prefix"], field=field, omitted=omitted):
                        self.setup_family(f)
                        self.body[field] = None
                        if omitted:
                            del self.body[field]
                        r = self.client.post(f["path"] + "/create", json=self.body)
                        self.assertEqual(r.status_code, 422, r.text)
                        self.assertEqual(self.db.calls, [])

    def test_oversized_legacy_metadata_is_not_silently_truncated_on_put(self):
        for f in FAMILIES:
            for suffix, limit in (("_nm", 200), ("_file_nm", 200), ("_rmk", 500)):
                with self.subTest(family=f["prefix"], suffix=suffix):
                    self.setup_family(f)
                    self.create(f)
                    field = f["prefix"] + suffix
                    self.db.rows[("channel-a", "code", 1)][field.upper()] = "x" * (limit + 1)
                    before = copy.deepcopy(self.db.rows)
                    r = self.client.put(f["path"] + "/update", json=self.target)
                    self.assertEqual(r.status_code, 409, r.text)
                    self.assertEqual(self.db.rows, before)
                    self.assertEqual(self.db.commits, 1)
                    # Explicitly replacing that metadata with a valid value is supported.
                    r = self.client.put(f["path"] + "/update", json=dict(self.target, **{field: "short"}))
                    self.assertEqual(r.status_code, 200, r.text)
                    self.assertEqual(self.db.rows[("channel-a", "code", 1)][field.upper()], "short")

    def test_empty_file_is_zero_bytes_and_null_post_is_no_file(self):
        for f in FAMILIES:
            for value, expected in ((None, None), ("", b"")):
                with self.subTest(family=f["prefix"], value=value):
                    self.setup_family(f)
                    field = f["prefix"] + "_file"
                    self.body[field] = value
                    self.create(f)
                    self.assertEqual(self.db.rows[("channel-a", "code", 1)][field.upper()], expected)
                    self.assertEqual(self.list(f)["items"][0][field], value)
                    r = self.client.put(f["path"] + "/update", json=dict(self.target, **{field: ""}))
                    self.assertEqual(r.status_code, 200, r.text)
                    self.assertEqual(self.db.rows[("channel-a", "code", 1)][field.upper()], b"")

    def test_preexisting_binary_is_encoded_without_modifying_database_bytes(self):
        for f in FAMILIES:
            with self.subTest(family=f["prefix"]):
                self.setup_family(f)
                p = f["prefix"].upper()
                key = "MOLD_CD" if p == "MOLD" else f["key"].upper()
                self.db.rows[("channel-a", "code", 1)] = {
                    "CHNL_CD": "channel-a", key: "code", f["seq"].upper(): 1,
                    p + "_NM": "legacy", p + "_FILE": bytes(range(256)),
                    p + "_FILE_NM": "legacy.bin", p + "_RMK": None, "DELT_FLG": "N"}
                before = copy.deepcopy(self.db.rows)
                encoded = self.list(f)["items"][0][f["prefix"] + "_file"]
                self.assertEqual(base64.b64decode(encoded), bytes(range(256)))
                self.assertEqual(self.db.rows, before)
                self.assertEqual(self.db.commits, 0)

    def test_mold_filename_required_nonempty_and_bounded(self):
        f = FAMILIES[2]
        for value in (None, "", "x" * 201):
            for omit in (False, True) if value is None else (False,):
                with self.subTest(value=value, omitted=omit):
                    self.setup_family(f)
                    self.body["mold_file_nm"] = value
                    if omit:
                        del self.body["mold_file_nm"]
                    r = self.client.post(f["path"] + "/create", json=self.body)
                    self.assertEqual(r.status_code, 422, r.text)
                    self.assertEqual(self.db.calls, [])

    def test_missing_or_other_channel_update_does_not_call_write_procedure(self):
        for f in FAMILIES:
            with self.subTest(family=f["prefix"]):
                self.setup_family(f)
                self.create(f)
                self.app.dependency_overrides[get_current_user] = lambda: {"chnlCd": "channel-b", "usrId": "user-b"}
                before = copy.deepcopy(self.db.rows)
                r = self.client.put(f["path"] + "/update", json=self.target)
                self.assertEqual(r.status_code, 404, r.text)
                self.assertEqual(self.db.rows, before)
                self.assertEqual(self.db.commits, 1)
                self.assertEqual(self.db.rollbacks, 1)
                self.assertEqual(self.db.closed_cursors, 1)
                self.app.dependency_overrides[get_current_user] = lambda: {"chnlCd": "channel-a", "usrId": "user-a"}

    def test_update_failure_rolls_back_and_closes_locking_cursor(self):
        for f in FAMILIES:
            with self.subTest(family=f["prefix"]):
                self.setup_family(f)
                self.create(f)
                self.db.fail_update = True
                with self.assertRaisesRegex(RuntimeError, "simulated procedure error"):
                    self.client.put(f["path"] + "/update", json=self.target)
                self.assertEqual(self.db.commits, 1)
                self.assertEqual(self.db.rollbacks, 1)
                self.assertEqual(self.db.closed_cursors, 1)

    def test_delete_routes_and_responses_unchanged(self):
        for f in FAMILIES:
            with self.subTest(family=f["prefix"]):
                self.setup_family(f)
                self.create(f)
                r = self.client.request("DELETE", f["path"] + "/delete", json=self.target)
                self.assertEqual(r.status_code, 200, r.text)
                self.assertEqual(r.json()["rtn_cd"], "00")
                self.assertEqual(self.list(f), {"items": [], "count": 0})

    def test_openapi_json_base64_examples_and_response_contract(self):
        schema = self.app.openapi()
        for f in FAMILIES:
            for method, suffix in (("post", "create"), ("put", "update")):
                with self.subTest(family=f["prefix"], method=method):
                    operation = schema["paths"][f["path"] + "/" + suffix][method]
                    content = operation["requestBody"]["content"]
                    self.assertEqual(set(content), {"application/json"})
                    ref = content["application/json"]["schema"]["$ref"].split("/")[-1]
                    model = schema["components"]["schemas"][ref]
                    field = model["properties"][f["prefix"] + "_file"]
                    self.assertEqual(field["contentEncoding"], "base64")
                    self.assertNotIn('"format": "binary"', str(field).replace("'", '"'))
                    base64.b64decode(model["examples"][0][f["prefix"] + "_file"], validate=True)
                    self.setup_family(f)
                    r = self.client.request(method.upper(), f["path"] + "/" + suffix,
                                            json=model["examples"][0])
                    self.assertEqual(r.status_code, 200 if method == "post" else 404, r.text)

    def test_registered_application_keeps_upper_list_and_delete_contracts(self):
        from app.main import app

        schema = app.openapi()
        paths = schema["paths"]
        mold = paths["/cd/mold"]["get"]
        eq = paths["/cd/eq"]["get"]
        self.assertEqual(mold.get("parameters", []), [])
        self.assertEqual(eq.get("parameters", []), [])
        components = schema["components"]["schemas"]
        self.assertEqual(set(components["MoldListResponse"]["properties"]), {"result", "message", "data"})
        self.assertIn("moldNo", components["MoldItem"]["properties"])
        self.assertIn("prodEqNo", components["EqListResponse"]["properties"])
        self.assertEqual(eq["responses"]["200"]["content"]["application/json"]["schema"]["type"], "array")
        self.assertIn("/dwg/itm/mst/list", paths)
        for f in FAMILIES:
            self.assertIn("delete", paths[f["path"] + "/delete"])
            get_ref = paths[f["path"] + "/list"]["get"]["responses"]["200"]["content"]["application/json"]["schema"]["$ref"].split("/")[-1]
            self.assertEqual(set(components[get_ref]["properties"]), {"items", "count"})
            item_ref = components[get_ref]["properties"]["items"]["items"]["$ref"].split("/")[-1]
            self.assertEqual(components[item_ref]["properties"][f["prefix"] + "_file"]["contentEncoding"], "base64")


if __name__ == "__main__":
    unittest.main()

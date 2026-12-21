"""Safety checks for the explicit integration runner; no live database access."""
import unittest

from verify_dwg_base64_rollback import CHANNEL, GuardedRaw


class PhysicalConnection:
    def __init__(self):
        self.executions = []
        self.commits = 0
        self.rollbacks = 0

    def cursor(self):
        return self

    def execute(self, sql, params):
        self.executions.append((sql, params))

    def commit(self):
        self.commits += 1

    def rollback(self):
        self.rollbacks += 1


class DrawingRollbackGuardTests(unittest.TestCase):
    def setUp(self):
        self.raw = PhysicalConnection()
        self.checks = 0

        def check():
            self.checks += 1

        self.guard = GuardedRaw(self.raw, check, 'marker', {'item': 'parent'})

    def test_service_commit_does_not_reach_physical_connection(self):
        self.guard.commit()
        self.assertEqual(self.raw.commits, 0)
        self.assertEqual(self.guard.suppressed_commits, 1)
        self.assertEqual(self.checks, 2)

    def test_unexpected_service_rollback_aborts_without_hiding_outer_state(self):
        with self.assertRaisesRegex(RuntimeError, 'abort whole integration run'):
            self.guard.rollback()
        self.assertEqual(self.raw.rollbacks, 0)

    def test_readonly_rehearsal_rejects_write_before_driver_execution(self):
        with self.assertRaisesRegex(AssertionError, 'Read-only rehearsal'):
            self.guard.cursor().execute(
                'EXEC dbo.SP_DWG_ITM_DWG_DTL_DEL @CHNL_CD=?, @ITM_CD=?, @ITM_DWG_SEQ=?;',
                (CHANNEL, 'parent', 1))
        self.assertEqual(self.raw.executions, [])

    def test_only_registered_new_rows_can_be_deleted(self):
        self.guard.allow_writes = True
        sql = 'EXEC dbo.SP_DWG_ITM_DWG_DTL_DEL @CHNL_CD=?, @ITM_CD=?, @ITM_DWG_SEQ=?;'
        with self.assertRaisesRegex(AssertionError, 'existing row'):
            self.guard.cursor().execute(sql, (CHANNEL, 'parent', 1))
        self.assertEqual(self.raw.executions, [])
        self.guard.created.add(('item', 'parent', 2))
        self.guard.cursor().execute(sql, (CHANNEL, 'parent', 2))
        self.assertEqual(len(self.raw.executions), 1)
        with self.assertRaises(AssertionError):
            self.guard.cursor().execute(sql, ('other-channel', 'parent', 2))
        self.assertEqual(len(self.raw.executions), 1)

    def test_ddl_unreviewed_sql_and_foreign_procedures_never_reach_driver(self):
        for sql in ('DELETE FROM dbo.TB_SYS_NTC', 'ALTER TABLE dbo.X ADD A INT',
                    'EXEC dbo.SP_SYS_NTC_DELETE @CHNL_CD=?;'):
            with self.subTest(sql=sql), self.assertRaises(AssertionError):
                self.guard.cursor().execute(sql, (CHANNEL,))
        self.assertEqual(self.raw.executions, [])


if __name__ == '__main__':
    unittest.main()

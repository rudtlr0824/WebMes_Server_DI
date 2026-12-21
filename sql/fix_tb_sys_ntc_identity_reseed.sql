/*
    대상 DB: KSTD
    목적:
      dbo.TB_SYS_NTC.NTC_NO의 IDENTITY 현재값이 numeric(8,0)의 최댓값
      99,999,999로 설정되어 신규 공지/개발요청 INSERT가 SQL Server 오류 8115로
      실패하는 문제를 복구한다.

    주의:
      - 운영 적용 전 백업 및 점검 창을 확보한다.
      - 실행 중 신규 공지/개발요청 INSERT와의 경합을 막기 위해 테이블 잠금을 사용한다.
      - 기존 행은 변경하지 않는다.
      - 실행 시점의 MAX(NTC_NO)를 사용하므로 451을 하드코딩하지 않는다.
*/

SET NOCOUNT ON;
SET XACT_ABORT ON;

DECLARE @MAX_NUMERIC_8 NUMERIC(8, 0) = 99999999;
DECLARE @MAX_NTC_NO NUMERIC(8, 0);
DECLARE @IDENT_CURRENT NUMERIC(38, 0);
DECLARE @SQL NVARCHAR(4000);

BEGIN TRY
    BEGIN TRANSACTION;

    SELECT @MAX_NTC_NO = ISNULL(MAX(NTC_NO), 0)
      FROM dbo.TB_SYS_NTC WITH (TABLOCKX, HOLDLOCK);

    SET @IDENT_CURRENT = IDENT_CURRENT('dbo.TB_SYS_NTC');

    SELECT @IDENT_CURRENT AS BEFORE_IDENT_CURRENT,
           @MAX_NTC_NO AS MAX_NTC_NO;

    IF @MAX_NTC_NO >= @MAX_NUMERIC_8
        THROW 50001, 'TB_SYS_NTC.NTC_NO has no remaining numeric(8,0) identity values.', 1;

    IF @IDENT_CURRENT <> @MAX_NTC_NO
    BEGIN
        SET @SQL =
            N'DBCC CHECKIDENT (''dbo.TB_SYS_NTC'', RESEED, '
            + CONVERT(NVARCHAR(30), @MAX_NTC_NO)
            + N') WITH NO_INFOMSGS;';

        EXEC sys.sp_executesql @SQL;
    END;

    IF CONVERT(NUMERIC(38, 0), IDENT_CURRENT('dbo.TB_SYS_NTC')) <> @MAX_NTC_NO
        THROW 50002, 'TB_SYS_NTC identity reseed verification failed.', 1;

    SELECT IDENT_CURRENT('dbo.TB_SYS_NTC') AS AFTER_IDENT_CURRENT,
           @MAX_NTC_NO + 1 AS NEXT_NTC_NO;

    COMMIT TRANSACTION;
END TRY
BEGIN CATCH
    IF XACT_STATE() <> 0
        ROLLBACK TRANSACTION;

    THROW;
END CATCH;

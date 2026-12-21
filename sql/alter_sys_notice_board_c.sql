-- Review before deployment. Not executed by application startup.
USE [KSTD];
GO
SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO

ALTER PROCEDURE [dbo].[SP_SYS_NTC_INSERT]
@CHNL_CD varchar(50), @TIT_DESC nvarchar(200), @SUBJ_DESC nvarchar(MAX), @FILE_NM nvarchar(200), @NTC_FILE varbinary(MAX), @LOGIN_USR_ID varchar(50), @NTC_CD varchar(1) = 'A'
WITH EXEC AS CALLER
AS
BEGIN
    SET NOCOUNT ON;

    IF @NTC_CD IS NULL OR @NTC_CD NOT IN ('A', 'C')
        THROW 50001, 'Invalid NTC_CD.', 1;

    INSERT INTO TB_SYS_NTC (
          CHNL_CD
        , NTC_CD
        -- ❌ NTC_NO 제거 (IDENTITY)
        , NTC_SEQ
        , TIT_DESC
        , SUBJ_DESC
        , FILE_NM
        , NTC_FILE
        , CRE_USR_ID
        , CRE_DT
        , UPD_USR_ID
        , UPD_DT
    )
    VALUES (
          @CHNL_CD
        , @NTC_CD
        , '1'
        , @TIT_DESC
        , @SUBJ_DESC
        , @FILE_NM
        , @NTC_FILE
        , @LOGIN_USR_ID
        , GETDATE()
        , @LOGIN_USR_ID
        , GETDATE()
    );
    /* 방금 등록된 공지사항 번호 반환 */
SELECT CAST(SCOPE_IDENTITY() AS INT) AS NTC_NO;
END;
GO

ALTER PROCEDURE dbo.SP_SYS_NTC_DETAIL
(
    @CHNL_CD VARCHAR(50),
    @NTC_NO  VARCHAR(200),
    @NTC_CD VARCHAR(1) = 'A'
)
AS
BEGIN
    SET NOCOUNT ON;

    IF @NTC_CD IS NULL OR @NTC_CD NOT IN ('A', 'C')
        THROW 50001, 'Invalid NTC_CD.', 1;

    SELECT
          (SELECT X.USR_N1ST_NM
             FROM dbo.TB_SYS_USR AS X
            WHERE X.CHNL_CD = T1.CHNL_CD
              AND X.USR_ID = T1.CRE_USR_ID
          ) AS CRE_USR_NM
        , CONVERT(VARCHAR, T1.CRE_DT, 23) AS CRE_DT
        , CONVERT(VARCHAR, T1.UPD_DT, 23) AS UPD_DT
        , T1.SUBJ_DESC
        , T1.FILE_NM
        , CASE
              WHEN T1.NTC_FILE IS NOT NULL
               AND DATALENGTH(T1.NTC_FILE) > 0
              THEN 1
              ELSE 0
          END AS HAS_FILE
    FROM dbo.TB_SYS_NTC AS T1
    WHERE T1.CHNL_CD = @CHNL_CD
      AND T1.NTC_CD = @NTC_CD
      AND T1.NTC_NO = @NTC_NO
      AND T1.NTC_SEQ = 1;
END;
GO

ALTER PROCEDURE dbo.SP_SYS_NTC_UPDATE
(
    @CHNL_CD     VARCHAR(50),
    @NTC_NO      INT,
    @TIT_DESC    NVARCHAR(200),
    @SUBJ_DESC   NVARCHAR(MAX),
    @UPD_USR_ID  VARCHAR(50),
    @NTC_CD VARCHAR(1) = 'A'
)
AS
BEGIN
    SET NOCOUNT ON;

    IF @NTC_CD IS NULL OR @NTC_CD NOT IN ('A', 'C')
        THROW 50001, 'Invalid NTC_CD.', 1;

    UPDATE TB_SYS_NTC
       SET TIT_DESC   = @TIT_DESC      -- 공지사항 제목
         , SUBJ_DESC  = @SUBJ_DESC     -- 공지사항 내용
         , UPD_USR_ID = @UPD_USR_ID    -- 수정자
         , UPD_DT     = GETDATE()      -- 수정일
     WHERE CHNL_CD = @CHNL_CD
       AND NTC_CD  = @NTC_CD
       AND NTC_NO  = @NTC_NO
       AND NTC_SEQ = '1';              -- 고정값
    SELECT @@ROWCOUNT AS AFFECTED_ROWS;
END
GO

ALTER PROCEDURE dbo.SP_SYS_NTC_DELETE
(
    @CHNL_CD VARCHAR(50),
    @NTC_NO  INT,
    @NTC_CD VARCHAR(1) = 'A'
)
AS
BEGIN
    SET NOCOUNT ON;

    IF @NTC_CD IS NULL OR @NTC_CD NOT IN ('A', 'C')
        THROW 50001, 'Invalid NTC_CD.', 1;

    DELETE FROM TB_SYS_NTC
     WHERE CHNL_CD = @CHNL_CD
       AND NTC_CD  = @NTC_CD      -- 공지사항/게시판 대상 유형
       AND NTC_NO  = @NTC_NO
       AND NTC_SEQ = '1';     -- 고정값
    SELECT @@ROWCOUNT AS AFFECTED_ROWS;
END
GO

ALTER PROCEDURE dbo.SP_SYS_NTC_FILE_UPDATE
(
    @CHNL_CD     VARCHAR(50),
    @NTC_CD      VARCHAR(1),
    @NTC_NO      NUMERIC(8, 0),
    @NTC_SEQ     NUMERIC(3, 0),
    @FILE_NM     VARCHAR(500),
    @NTC_FILE    VARBINARY(MAX),
    @UPD_USR_ID  VARCHAR(20)
)
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    IF @NTC_CD NOT IN ('A', 'B', 'C')
        THROW 50001, 'Invalid NTC_CD.', 1;

    BEGIN TRY
        BEGIN TRANSACTION;

        UPDATE dbo.TB_SYS_NTC
           SET FILE_NM     = @FILE_NM
             , NTC_FILE    = @NTC_FILE
             , UPD_USR_ID  = @UPD_USR_ID
             , UPD_DT      = GETDATE()
         WHERE CHNL_CD = @CHNL_CD
           AND NTC_CD  = @NTC_CD
           AND NTC_NO  = @NTC_NO
           AND NTC_SEQ = @NTC_SEQ;

        DECLARE @AFFECTED_ROWS INT = @@ROWCOUNT;

        COMMIT TRANSACTION;

        SELECT @AFFECTED_ROWS AS AFFECTED_ROWS;
    END TRY
    BEGIN CATCH
        IF XACT_STATE() <> 0
            ROLLBACK TRANSACTION;
        THROW;
    END CATCH;
END;
GO

-- Omitted boundaries mean an open interval; request list uses a separate procedure.
ALTER PROCEDURE dbo.SP_SYS_NTC_LIST
(
    @CHNL_CD VARCHAR(50),
    @NTC_CD  CHAR(1),
    @FM_DT   DATETIME,
    @TO_DT   DATETIME
)
AS
BEGIN
    SET NOCOUNT ON;

    SELECT
        ROW_NUMBER() OVER (ORDER BY CRE_DT DESC) AS RN,
        TIT_DESC,
        CONVERT(VARCHAR, CRE_DT, 23) AS CRE_DT,
        NTC_NO
    FROM TB_SYS_NTC
    WHERE CHNL_CD = @CHNL_CD
      AND NTC_CD  = @NTC_CD
      AND (@FM_DT IS NULL OR CRE_DT >= DATEADD(DAY, DATEDIFF(DAY, 0, @FM_DT), 0))
      AND (@TO_DT IS NULL OR CRE_DT < DATEADD(DAY, DATEDIFF(DAY, 0, @TO_DT) + 1, 0));
END;
GO

ALTER PROCEDURE dbo.SP_SYS_NTC_FILE_DELETE
(
    @CHNL_CD     VARCHAR(50),
    @NTC_CD      VARCHAR(1),
    @NTC_NO      NUMERIC(8, 0),
    @NTC_SEQ     NUMERIC(3, 0),
    @UPD_USR_ID  VARCHAR(20)
)
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    IF @NTC_CD NOT IN ('A', 'B', 'C')
        THROW 50001, 'Invalid NTC_CD.', 1;

    BEGIN TRY
        BEGIN TRANSACTION;

        UPDATE dbo.TB_SYS_NTC
           SET FILE_NM     = NULL
             , NTC_FILE    = NULL
             , UPD_USR_ID  = @UPD_USR_ID
             , UPD_DT      = GETDATE()
         WHERE CHNL_CD = @CHNL_CD
           AND NTC_CD  = @NTC_CD
           AND NTC_NO  = @NTC_NO
           AND NTC_SEQ = @NTC_SEQ
           AND NTC_FILE IS NOT NULL
           AND DATALENGTH(NTC_FILE) > 0;

        DECLARE @AFFECTED_ROWS INT = @@ROWCOUNT;

        COMMIT TRANSACTION;

        SELECT @AFFECTED_ROWS AS AFFECTED_ROWS;
    END TRY
    BEGIN CATCH
        IF XACT_STATE() <> 0
            ROLLBACK TRANSACTION;
        THROW;
    END CATCH;
END;
GO

ALTER PROCEDURE dbo.SP_SYS_NTC_FILE_DOWNLOAD
(
    @CHNL_CD  VARCHAR(50),
    @NTC_CD   VARCHAR(1),
    @NTC_NO   NUMERIC(8, 0),
    @NTC_SEQ  NUMERIC(3, 0)
)
AS
BEGIN
    SET NOCOUNT ON;

    IF @NTC_CD NOT IN ('A', 'B', 'C')
        THROW 50001, 'Invalid NTC_CD.', 1;

    SELECT FILE_NM
         , NTC_FILE
      FROM dbo.TB_SYS_NTC
     WHERE CHNL_CD = @CHNL_CD
       AND NTC_CD  = @NTC_CD
       AND NTC_NO  = @NTC_NO
       AND NTC_SEQ = @NTC_SEQ;
END;
GO

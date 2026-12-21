/*
    KSTD purchase-order procedures backup before CURR_CD deployment.
    Captured from sys.sql_modules on 2026-10-09 (Asia/Seoul).
*/
USE KSTD;
GO

CREATE OR ALTER PROCEDURE dbo.SP_PUR_ORD_MST_INSERT
    @CHNL_CD     NVARCHAR(10),
    @AREA_CD     NVARCHAR(10),
    @PUR_CO_CD   NVARCHAR(20),
    @PUR_DT      DATETIME,
    @PUR_ITM_CD  NVARCHAR(30) = NULL,
    @PUR_DUE_DT  DATETIME     = NULL,
    @PUR_CLZ_FLG NVARCHAR(1)  = NULL,
    @PUR_RMK     NVARCHAR(2000) = NULL,
    @CRE_USR_ID  NVARCHAR(20),
    @UPD_USR_ID  NVARCHAR(20),
    @PUR_WK_CD   NVARCHAR(30) = NULL,
    @SL_RLSE_NO  NVARCHAR(30) = NULL
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    DECLARE @RTN_CD     NVARCHAR(10)  = 'OK';
    DECLARE @RTN_MSG    NVARCHAR(200) = N'정상 처리되었습니다.';
    DECLARE @PUR_ORD_NO NVARCHAR(30);

    BEGIN TRY
        BEGIN TRAN;

        SELECT @PUR_ORD_NO = dbo.FF_NO_FMT(@CHNL_CD, 'PUR', @AREA_CD)
          FROM CPY_T
         WHERE NO = 1;

        UPDATE TB_SYS_NO_FMT
           SET LST_FMT_NO = @PUR_ORD_NO
         WHERE TBL_ID  = 'PUR'
           AND CHNL_CD = @CHNL_CD
           AND AREA_CD = @AREA_CD;

        INSERT INTO TB_PUR_ORD
        (
            PUR_ORD_NO
          , AREA_CD
          , PUR_CO_CD
          , PUR_DT
          , PUR_ITM_CD
          , PUR_DUE_DT
          , PUR_CLZ_FLG
          , PUR_RMK
          , CRE_USR_ID
          , CRE_DT
          , UPD_USR_ID
          , UPD_DT
          , CHNL_CD
          , PUR_WK_CD
          , PUR_SL_RLSE_NO
        )
        VALUES
        (
            @PUR_ORD_NO
          , @AREA_CD
          , @PUR_CO_CD
          , @PUR_DT
          , @PUR_ITM_CD
          , @PUR_DUE_DT
          , @PUR_CLZ_FLG
          , @PUR_RMK
          , @CRE_USR_ID
          , GETDATE()
          , @UPD_USR_ID
          , GETDATE()
          , @CHNL_CD
          , @PUR_WK_CD
          , @SL_RLSE_NO
        );

        COMMIT TRAN;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRAN;
        SET @RTN_CD  = 'ERR';
        SET @RTN_MSG = ERROR_MESSAGE();
    END CATCH

    SELECT @RTN_CD AS RTN_CD, @RTN_MSG AS RTN_MSG, @PUR_ORD_NO AS PUR_ORD_NO;
END
GO

CREATE OR ALTER PROCEDURE dbo.SP_PUR_ORD_MST_UPDATE
    @CHNL_CD         NVARCHAR(10),
    @PUR_ORD_NO      NVARCHAR(30),
    @AREA_CD         NVARCHAR(10),
    @PUR_CO_CD       NVARCHAR(20),
    @PUR_DT          DATETIME,
    @PUR_ITM_CD      NVARCHAR(30)   = NULL,
    @PUR_DUE_DT      DATETIME       = NULL,
    @PUR_RMK         NVARCHAR(2000) = NULL,
    @PUR_NM          NVARCHAR(200)  = NULL,
    @PUR_CTRT_NM     NVARCHAR(200)  = NULL,
    @PY_GV_CNDTN     NVARCHAR(200)  = NULL,
    @PUR_N1ST_CD     NVARCHAR(30)   = NULL,
    @PUR_N2ND_CD     NVARCHAR(30)   = NULL,
    @PUR_DOC_FILE    VARBINARY(MAX) = NULL,
    @PUR_DOC_FILE_NM NVARCHAR(200)  = NULL,
    @UPD_USR_ID      NVARCHAR(20)
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @RTN_CD  NVARCHAR(10)  = 'OK';
    DECLARE @RTN_MSG NVARCHAR(200) = N'정상 처리되었습니다.';

    BEGIN TRY
        UPDATE TB_PUR_ORD
           SET PUR_CO_CD       = @PUR_CO_CD
             , PUR_DT          = @PUR_DT
             , PUR_ITM_CD      = @PUR_ITM_CD
             , PUR_DUE_DT      = @PUR_DUE_DT
             , PUR_RMK         = @PUR_RMK
             , PUR_NM          = @PUR_NM
             , PUR_CTRT_NM     = @PUR_CTRT_NM
             , PY_GV_CNDTN     = @PY_GV_CNDTN
             , PUR_N1ST_CD     = @PUR_N1ST_CD
             , PUR_N2ND_CD     = @PUR_N2ND_CD
             , PUR_DOC_FILE    = CASE WHEN @PUR_DOC_FILE IS NOT NULL THEN @PUR_DOC_FILE ELSE PUR_DOC_FILE END
             , PUR_DOC_FILE_NM = @PUR_DOC_FILE_NM
             , UPD_USR_ID      = @UPD_USR_ID
             , UPD_DT          = GETDATE()
         WHERE PUR_ORD_NO = @PUR_ORD_NO
           AND AREA_CD    = @AREA_CD
           AND CHNL_CD    = @CHNL_CD;

        IF @@ROWCOUNT = 0
        BEGIN
            SET @RTN_CD  = 'ERR';
            SET @RTN_MSG = N'수정할 발주서를 찾을 수 없습니다.';
        END
    END TRY
    BEGIN CATCH
        SET @RTN_CD  = 'ERR';
        SET @RTN_MSG = ERROR_MESSAGE();
    END CATCH

    SELECT @RTN_CD AS RTN_CD, @RTN_MSG AS RTN_MSG;
END
GO

CREATE OR ALTER PROCEDURE dbo.SP_PUR_ORD_MST_LIST
    @CHNL_CD NVARCHAR(10),
    @AREA_CD NVARCHAR(10),
    @FM_DT   DATETIME,
    @TO_DT   DATETIME
AS
BEGIN
    SET NOCOUNT ON;

    SELECT
           T1.CHNL_CD
         , T1.AREA_CD
         , CONVERT(VARCHAR(10), T1.PUR_DT, 23)     AS PUR_DT
         , CONVERT(VARCHAR(10), T1.PUR_DUE_DT, 23) AS PUR_DUE_DT
         , T1.PUR_CO_CD
         , T11.CO_NM
         , T11.CNTC_MAN_PHN_NO                     AS HDQTR_PHN_NO
         , T11.HDQTR_FAX_NO                        AS HDQTR_FAX_NO
         , T1.PUR_ORD_NO
         , T1.UPD_USR_ID
         , (SELECT X.USR_N1ST_NM FROM TB_SYS_USR X WHERE 1 = 1 AND X.CHNL_CD = T1.CHNL_CD AND X.USR_ID = T1.UPD_USR_ID) AS UPD_USR_NM
         , T1.PUR_SL_RLSE_NO AS SL_RLSE_NO
         , (SELECT X.SL_PJ_CD FROM TB_SL_RLSE X WHERE 1 = 1 AND X.CHNL_CD = T1.CHNL_CD AND X.SL_RLSE_NO = T1.PUR_SL_RLSE_NO) AS SL_PJ_CD
         , T1.PUR_RMK
         , T1.PUR_NM
         , T1.PUR_CTRT_NM
         , T1.PY_GV_CNDTN
         , T1.PUR_N1ST_CD
         , T1.PUR_N2ND_CD
         , T1.PUR_DOC_FILE_NM
      FROM TB_PUR_ORD T1
           LEFT JOIN TB_CD_CO T11
                  ON T11.CHNL_CD = T1.CHNL_CD
                 AND T11.CO_NO   = T1.PUR_CO_CD
     WHERE T1.CHNL_CD = @CHNL_CD
       AND T1.AREA_CD = @AREA_CD
       AND T1.PUR_DT >= @FM_DT
       AND T1.PUR_DT <= @TO_DT
     ORDER BY T1.PUR_ORD_NO DESC;
END
GO

CREATE OR ALTER PROCEDURE dbo.SP_PUR_ORD_MST_SUB_LIST
    @CHNL_CD    NVARCHAR(10),
    @PUR_ORD_NO NVARCHAR(30)
AS
BEGIN
    SET NOCOUNT ON;

    SELECT T1.CHNL_CD AS CHNL_CD
         , T1.PUR_ORD_NO
         , T1.PUR_CO_CD
         , T2.CO_NM
         , T1.AREA_CD
         , dbo.CD_SYS_CLSS_FNC(T1.CHNL_CD, 'L-002', T1.AREA_CD) AS AREA_NM
         , CONVERT(VARCHAR, T1.PUR_DT, 23) AS PUR_DT
         , T1.PUR_ITM_CD
         , dbo.CD_SYS_CLSS_FNC(T1.CHNL_CD, 'S-054', T1.PUR_ITM_CD) AS PUR_ITM_NM
         , CONVERT(VARCHAR, T1.PUR_DUE_DT, 23) AS PUR_DUE_DT
         , T1.PUR_CLZ_FLG
         , T1.PUR_RMK
         , T1.PUR_NM
         , T1.PUR_CTRT_NM
         , T1.PY_GV_CNDTN
         , T1.PUR_N1ST_CD
         , dbo.CD_SYS_CLSS_FNC(T1.CHNL_CD, 'L-111', T1.PUR_N1ST_CD) AS PUR_N1ST_NM
         , T1.PUR_N2ND_CD
         , dbo.CD_SYS_CLSS_FNC(T1.CHNL_CD, 'S-053', T1.PUR_N2ND_CD) AS PUR_N2ND_NM
         , T1.PUR_DOC_FILE_NM
         , T1.PUR_DOC_FILE
         , T1.CRE_USR_ID
         , dbo.USR_NM_FNC(T1.CHNL_CD, T1.CRE_USR_ID) AS CRE_USR_NM
         , CONVERT(VARCHAR, T1.CRE_DT, 121) AS CRE_DT
         , T1.UPD_USR_ID
         , (SELECT CONVERT(VARCHAR, X.UPD_DT, 121)
              FROM TB_PUR_ORD_DTL X
             WHERE X.CHNL_CD    = T1.CHNL_CD
               AND X.PUR_ORD_NO = T1.PUR_ORD_NO
               AND X.PUR_ORD_SEQ = (SELECT MAX(Y.PUR_ORD_SEQ) FROM TB_PUR_ORD_DTL Y WHERE Y.PUR_ORD_NO = T1.PUR_ORD_NO)
           ) AS UPD_DT
         , T2.HDQTR_PHN_NO
      FROM TB_PUR_ORD    T1
         , TB_CD_CO      T2
     WHERE T1.CHNL_CD    = @CHNL_CD
       AND T1.CHNL_CD    = T2.CHNL_CD
       AND T1.PUR_CO_CD  = T2.CO_NO
       AND T1.PUR_ORD_NO = @PUR_ORD_NO;
END
GO

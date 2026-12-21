USE KSTD;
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
    @UPD_USR_ID      NVARCHAR(20),
    @CURR_CD         VARCHAR(20)    = NULL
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
             , CURR_CD         = CASE WHEN @CURR_CD IS NOT NULL THEN @CURR_CD ELSE CURR_CD END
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

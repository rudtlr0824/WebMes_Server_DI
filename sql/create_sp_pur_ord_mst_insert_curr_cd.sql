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
    @SL_RLSE_NO  NVARCHAR(30) = NULL,
    @CURR_CD     VARCHAR(20)   = NULL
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
          , CURR_CD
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
          , COALESCE(NULLIF(LTRIM(RTRIM(@CURR_CD)), ''), 'KRW')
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

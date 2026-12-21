ALTER PROCEDURE [dbo].[SP_SAL_SL_DTL_INS]
    @CHNL_CD varchar(50),
    @SL_RLSE_NO varchar(50),
    @SL_RLSE_SEQ int = NULL,
    @SL_ITM_CD varchar(50),
    @HS_ORD_NO varchar(50) = NULL,
    @SL_ITM_PRC_VAL decimal(18, 2) = NULL,
    @SL_ITM_QTY decimal(18, 3) = NULL,
    @SL_ITM_RMK nvarchar(200) = NULL,
    @IN_REQ_DT date,
    @LOGIN_USR_ID varchar(50)
WITH EXEC AS CALLER
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    DECLARE @NEW_SL_RLSE_SEQ int;

    BEGIN TRY
        BEGIN TRANSACTION;

        -- The range lock serializes sequence allocation for the same order.
        SELECT @NEW_SL_RLSE_SEQ = ISNULL(MAX(SL_RLSE_SEQ), 0) + 1
          FROM dbo.TB_SL_RLSE_DTL WITH (UPDLOCK, HOLDLOCK)
         WHERE CHNL_CD = @CHNL_CD
           AND SL_RLSE_NO = @SL_RLSE_NO;

        INSERT INTO dbo.TB_SL_RLSE_DTL
        (
            CHNL_CD,
            SL_RLSE_NO,
            SL_RLSE_SEQ,
            SL_ITM_AMT,
            SL_ITM_CD,
            HS_ORD_NO,
            SL_ITM_PRC_VAL,
            SL_ITM_QTY,
            SL_ITM_RMK,
            IN_REQ_DT,
            CRE_USR_ID,
            CRE_DT,
            UPD_USR_ID,
            UPD_DT
        )
        VALUES
        (
            @CHNL_CD,
            @SL_RLSE_NO,
            @NEW_SL_RLSE_SEQ,
            CAST(
                ISNULL(@SL_ITM_QTY, 0) * ISNULL(@SL_ITM_PRC_VAL, 0)
                AS decimal(18, 3)
            ),
            @SL_ITM_CD,
            @HS_ORD_NO,
            @SL_ITM_PRC_VAL,
            @SL_ITM_QTY,
            @SL_ITM_RMK,
            @IN_REQ_DT,
            @LOGIN_USR_ID,
            GETDATE(),
            @LOGIN_USR_ID,
            GETDATE()
        );

        COMMIT TRANSACTION;

        SELECT
            'OK' AS RTN_CD,
            'SUCCESS' AS RTN_MSG,
            @NEW_SL_RLSE_SEQ AS SL_RLSE_SEQ;
    END TRY
    BEGIN CATCH
        IF XACT_STATE() <> 0
            ROLLBACK TRANSACTION;

        IF ERROR_NUMBER() IN (2601, 2627)
            THROW 50001, N'이미 등록된 수주 상세 순번입니다.', 1;

        THROW;
    END CATCH;
END;

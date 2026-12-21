CREATE PROCEDURE dbo.SP_SYS_NTC_FILE_DELETE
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

    IF @NTC_CD NOT IN ('A', 'B')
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

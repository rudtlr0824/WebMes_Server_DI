CREATE PROCEDURE dbo.SP_SYS_RQST_ANS_UPDATE
(
    @CHNL_CD       VARCHAR(50),
    @NTC_NO        NUMERIC(8, 0),
    @NTC_ANS_DESC  VARCHAR(MAX),
    @UPD_USR_ID    VARCHAR(20)
)
AS
BEGIN
    SET NOCOUNT ON;

    UPDATE dbo.TB_SYS_NTC
       SET NTC_ANS_DESC = @NTC_ANS_DESC
         , ANS_USR_ID = CASE
                            WHEN NULLIF(LTRIM(RTRIM(NTC_ANS_DESC)), '') IS NULL
                             AND NULLIF(LTRIM(RTRIM(@NTC_ANS_DESC)), '') IS NOT NULL
                             AND ANS_USR_ID IS NULL
                             AND ANS_CRE_DT IS NULL
                            THEN @UPD_USR_ID
                            ELSE ANS_USR_ID
                        END
         , ANS_CRE_DT = CASE
                            WHEN NULLIF(LTRIM(RTRIM(NTC_ANS_DESC)), '') IS NULL
                             AND NULLIF(LTRIM(RTRIM(@NTC_ANS_DESC)), '') IS NOT NULL
                             AND ANS_USR_ID IS NULL
                             AND ANS_CRE_DT IS NULL
                            THEN GETDATE()
                            ELSE ANS_CRE_DT
                        END
         , ANS_UPD_DT = CASE
                            WHEN NTC_ANS_DESC <> @NTC_ANS_DESC
                              OR (NTC_ANS_DESC IS NULL AND @NTC_ANS_DESC IS NOT NULL)
                              OR (NTC_ANS_DESC IS NOT NULL AND @NTC_ANS_DESC IS NULL)
                            THEN GETDATE()
                            ELSE ANS_UPD_DT
                        END
         , UPD_USR_ID = @UPD_USR_ID
         , UPD_DT     = GETDATE()
     WHERE CHNL_CD = @CHNL_CD
       AND NTC_CD  = 'B'
       AND NTC_NO  = @NTC_NO
       AND NTC_SEQ = 1;
END;

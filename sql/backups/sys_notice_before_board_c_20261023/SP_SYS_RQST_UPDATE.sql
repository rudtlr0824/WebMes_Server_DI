CREATE PROCEDURE dbo.SP_SYS_RQST_UPDATE
(
    @CHNL_CD        VARCHAR(50),
    @NTC_NO         INT,
    @TIT_DESC       VARCHAR(200),
    @SUBJ_DESC      TEXT,
    @NTC_STS_CD     VARCHAR(1) = NULL,
    @UPD_USR_ID     VARCHAR(50),
    @NTC_ANS_DESC   VARCHAR(MAX) = NULL,
    @NTC_ANS_UPD_YN BIT = 0
)
AS
BEGIN
    SET NOCOUNT ON;

    UPDATE TB_SYS_NTC
       SET TIT_DESC   = @TIT_DESC
         , SUBJ_DESC  = @SUBJ_DESC
         , NTC_STS_CD = COALESCE(@NTC_STS_CD, NTC_STS_CD)
         , NTC_ANS_DESC = CASE
                              WHEN @NTC_ANS_UPD_YN = 1
                              THEN @NTC_ANS_DESC
                              ELSE NTC_ANS_DESC
                          END
         , ANS_USR_ID = CASE
                            WHEN @NTC_ANS_UPD_YN = 1
                             AND NULLIF(LTRIM(RTRIM(NTC_ANS_DESC)), '') IS NULL
                             AND NULLIF(LTRIM(RTRIM(@NTC_ANS_DESC)), '') IS NOT NULL
                             AND ANS_USR_ID IS NULL
                             AND ANS_CRE_DT IS NULL
                            THEN @UPD_USR_ID
                            ELSE ANS_USR_ID
                        END
         , ANS_CRE_DT = CASE
                            WHEN @NTC_ANS_UPD_YN = 1
                             AND NULLIF(LTRIM(RTRIM(NTC_ANS_DESC)), '') IS NULL
                             AND NULLIF(LTRIM(RTRIM(@NTC_ANS_DESC)), '') IS NOT NULL
                             AND ANS_USR_ID IS NULL
                             AND ANS_CRE_DT IS NULL
                            THEN GETDATE()
                            ELSE ANS_CRE_DT
                        END
         , ANS_UPD_DT = CASE
                            WHEN @NTC_ANS_UPD_YN = 1
                             AND (
                                    NTC_ANS_DESC <> @NTC_ANS_DESC
                                 OR (NTC_ANS_DESC IS NULL AND @NTC_ANS_DESC IS NOT NULL)
                                 OR (NTC_ANS_DESC IS NOT NULL AND @NTC_ANS_DESC IS NULL)
                                 )
                            THEN GETDATE()
                            ELSE ANS_UPD_DT
                        END
         , UPD_USR_ID = @UPD_USR_ID
         , UPD_DT     = GETDATE()
     WHERE CHNL_CD = @CHNL_CD
       AND NTC_NO  = @NTC_NO
       AND NTC_SEQ = '1';
END;

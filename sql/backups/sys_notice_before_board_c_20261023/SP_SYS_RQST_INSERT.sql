CREATE PROCEDURE [dbo].[SP_SYS_RQST_INSERT]
@CHNL_CD varchar(50), @TIT_DESC nvarchar(200), @SUBJ_DESC nvarchar(MAX), @FILE_NM nvarchar(200), @NTC_FILE varbinary(MAX), @LOGIN_USR_ID varchar(50)
WITH EXEC AS CALLER
AS
BEGIN
    SET NOCOUNT ON;

    INSERT INTO TB_SYS_NTC (
          CHNL_CD
        , NTC_CD
        , NTC_SEQ
        , NTC_STS_CD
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
        , 'B'
        , '1'
        , 'R'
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
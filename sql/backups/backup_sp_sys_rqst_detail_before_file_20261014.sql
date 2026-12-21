CREATE PROCEDURE dbo.SP_SYS_RQST_DETAIL
(
    @CHNL_CD VARCHAR(50),
    @NTC_NO  VARCHAR(200)
)
AS
BEGIN
    SET NOCOUNT ON;

    SELECT
          (SELECT X.USR_N1ST_NM
             FROM dbo.TB_SYS_USR AS X
            WHERE X.CHNL_CD = T1.CHNL_CD
              AND X.USR_ID = T1.CRE_USR_ID
          ) AS CRE_USR_NM
        , CONVERT(VARCHAR, T1.CRE_DT, 23) AS CRE_DT
        , CONVERT(VARCHAR, T1.UPD_DT, 23) AS UPD_DT
        , T1.SUBJ_DESC
        , T1.NTC_ANS_DESC
        , T1.ANS_USR_ID
        , T2.USR_N1ST_NM AS ANS_USR_NM
        , CONVERT(VARCHAR, T1.ANS_CRE_DT, 23) AS ANS_CRE_DT
        , CONVERT(VARCHAR, T1.ANS_UPD_DT, 23) AS ANS_UPD_DT
        , T1.NTC_STS_CD
        , CASE T1.NTC_STS_CD
              WHEN 'R' THEN N'요청접수'
              WHEN 'G' THEN N'진행중'
              WHEN 'E' THEN N'완료'
          END AS NTC_STS_NM
        , T1.FILE_NM
        , CASE
              WHEN T1.FILE_NM IS NOT NULL
               AND LTRIM(RTRIM(T1.FILE_NM)) <> ''
               AND T1.NTC_FILE IS NOT NULL
               AND DATALENGTH(T1.NTC_FILE) > 0
              THEN 1
              ELSE 0
          END AS HAS_FILE
    FROM dbo.TB_SYS_NTC AS T1
    LEFT JOIN dbo.TB_SYS_USR AS T2
      ON T2.CHNL_CD = T1.CHNL_CD
     AND T2.USR_ID = T1.ANS_USR_ID
    WHERE T1.CHNL_CD = @CHNL_CD
      AND T1.NTC_CD = 'B'
      AND T1.NTC_NO = @NTC_NO;
END;

/* ============================================================
   프로시저 : SP_SAL_RTN_IGS_LIST
   메뉴     : 영업관리 > 반품(등록)입고
   기능     : 판매출고 IGS 반품대상 조회

   [조회조건]
   @CHNL_CD : 채널코드
   @FM_DT   : 출고 시작일자
   @TO_DT   : 출고 종료일자
   @CO_NO   : 거래처코드 (NULL = 전체)
   @AREA_CD : 영업지역 (NULL = 전체)

   [반품가능수량]
   원출고수량 - 기존 유효 반품신청수량

   [유효 반품상태]
   R : 승인대기
   A : 승인완료
   C : 취소 (수량 제외)

   ※ IGS 출고 데이터만 조회
   ※ 원출고번호 + 순번 기준
   ※ 조회 전용, 재고 변경 없음
   ============================================================ */

ALTER PROCEDURE dbo.SP_SAL_RTN_IGS_LIST
      @CHNL_CD VARCHAR(50)
    , @FM_DT VARCHAR(10)
    , @TO_DT VARCHAR(10)
    , @CO_NO VARCHAR(50) = NULL
    , @AREA_CD VARCHAR(20) = NULL
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @FM_DATE DATE = TRY_CONVERT(DATE, @FM_DT, 23)
          , @TO_DATE DATE = TRY_CONVERT(DATE, @TO_DT, 23);

    SET @CHNL_CD = NULLIF(LTRIM(RTRIM(@CHNL_CD)), '');
    SET @CO_NO = NULLIF(LTRIM(RTRIM(@CO_NO)), '');
    SET @AREA_CD = NULLIF(LTRIM(RTRIM(@AREA_CD)), '');

    IF @CHNL_CD IS NULL
        THROW 53001, 'CHNL_CD is required.', 1;

    IF @FM_DATE IS NULL OR @TO_DATE IS NULL
        THROW 53002, 'Invalid date range.', 1;

    IF @FM_DATE > @TO_DATE
        THROW 53003, 'FM_DT cannot be greater than TO_DT.', 1;

    IF @TO_DATE = '9999-12-31'
        THROW 53004, 'TO_DT must be earlier than 9999-12-31.', 1;

    /* 기존 반품신청 중 유효수량 집계 */
    ;WITH RTN_SUM AS
    (
        SELECT CHNL_CD
             , ORG_INSRL_NO
             , ORG_INSRL_SEQ
             , SUM(CASE WHEN RTN_ST IN ('R','A')
                        THEN ISNULL(RTN_QTY, 0)
                        ELSE 0 END) AS RTN_QTY
             , SUM(CASE WHEN RTN_ST = 'R'
                        THEN ISNULL(RTN_QTY, 0)
                        ELSE 0 END) AS WAIT_QTY
             , SUM(CASE WHEN RTN_ST = 'A'
                        THEN ISNULL(RTN_QTY, 0)
                        ELSE 0 END) AS APRV_QTY
        FROM dbo.TB_SAL_RTN_DTL
        WHERE CHNL_CD = @CHNL_CD
        GROUP BY CHNL_CD, ORG_INSRL_NO, ORG_INSRL_SEQ
    ),
    BASE AS
    (
        SELECT D.CHNL_CD
             , D.INSRL_NO
             , D.INSRL_SEQ
             , M.INAUD_DT
             , COALESCE(NULLIF(SM.SL_AREA_CD, ''),
                        NULLIF(M.AREA_CD, '')) AS AREA_CD
             , COALESCE(NULLIF(D.CO_NO, ''),
                        NULLIF(M.CO_CD, '')) AS CO_NO
             , CO.CO_NM
             , D.ORD_NO AS SL_RLSE_NO
             , D.ORD_SEQ AS SL_RLSE_SEQ
             , D.ITM_CD
             , I.ITM_NM
             , I.ITM_SZ_NM
             , D.INAUD_QTY AS OUT_QTY
             , D.INAUD_PRC AS OUT_PRC
             , D.INAUD_AMT AS OUT_AMT
             , D.LOC_CD AS OUT_LOC_CD
             , D.LOT_NO
             , ISNULL(R.RTN_QTY, 0) AS RTN_QTY
             , ISNULL(R.WAIT_QTY, 0) AS WAIT_QTY
             , ISNULL(R.APRV_QTY, 0) AS APRV_QTY
             , ISNULL(D.INAUD_QTY, 0) - ISNULL(R.RTN_QTY, 0) AS RTN_AVAIL_QTY
        FROM dbo.TB_INAUD_DTL D
        INNER JOIN dbo.TB_INAUD_MAST M
           ON M.CHNL_CD = D.CHNL_CD
          AND M.INSRL_NO = D.INSRL_NO
        LEFT JOIN dbo.TB_SL_RLSE SM
           ON SM.CHNL_CD = D.CHNL_CD
          AND SM.SL_RLSE_NO = D.ORD_NO
        LEFT JOIN dbo.TB_CD_ITM I
           ON I.CHNL_CD = D.CHNL_CD
          AND I.ITM_CD = D.ITM_CD
        LEFT JOIN dbo.TB_CD_CO CO
           ON CO.CHNL_CD = D.CHNL_CD
          AND CO.CO_NO = COALESCE(NULLIF(D.CO_NO, ''), NULLIF(M.CO_CD, ''))
        LEFT JOIN RTN_SUM R
           ON R.CHNL_CD = D.CHNL_CD
          AND R.ORG_INSRL_NO = D.INSRL_NO
          AND R.ORG_INSRL_SEQ = D.INSRL_SEQ
        WHERE D.CHNL_CD = @CHNL_CD
          AND D.INAUD_CD = 'IGS'
          AND M.INAUD_DT >= @FM_DATE
          AND M.INAUD_DT < DATEADD(DAY, 1, @TO_DATE)
          AND (@CO_NO IS NULL OR COALESCE(NULLIF(D.CO_NO, ''), NULLIF(M.CO_CD, '')) = @CO_NO)
          AND (@AREA_CD IS NULL OR COALESCE(NULLIF(SM.SL_AREA_CD, ''), NULLIF(M.AREA_CD, '')) = @AREA_CD)
    )

    SELECT ROW_NUMBER() OVER (ORDER BY INAUD_DT DESC, INSRL_NO DESC, INSRL_SEQ) AS RN
         , INSRL_NO
         , INSRL_SEQ
         , CONVERT(VARCHAR(10), INAUD_DT, 23) AS INAUD_DT
         , AREA_CD
         , CO_NO
         , CO_NM
         , SL_RLSE_NO
         , SL_RLSE_SEQ
         , ITM_CD
         , ITM_NM
         , ITM_SZ_NM
         , OUT_QTY
         , OUT_PRC
         , OUT_AMT
         , OUT_LOC_CD
         , LOT_NO
         , RTN_QTY
         , WAIT_QTY
         , APRV_QTY
         , RTN_AVAIL_QTY
    FROM BASE
    ORDER BY INAUD_DT DESC, INSRL_NO DESC, INSRL_SEQ
    OPTION (RECOMPILE);
END;
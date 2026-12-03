import streamlit as st

from 공통 import DB연결, 로그인확인, 모델학습

st.set_page_config(page_title="시세 분석", page_icon="📊")
연결, 마우스 = DB연결()
회원 = 로그인확인()

if 회원 is not None:
    st.title("지난 거래 시세 분석")

    모델, 베이스라인MAE, 모델MAE = 모델학습(연결)
    마우스.execute("SELECT COUNT(*) FROM 시세")
    전체건수 = 마우스.fetchone()[0]
    공부용건수 = int(전체건수 * 0.8)
    시험용건수 = 전체건수 - 공부용건수

    st.write(f"공부용 데이터: {공부용건수}건")
    st.write(f"시험용 데이터: {시험용건수}건")
    st.write(f"베이스라인 MAE: {베이스라인MAE:,.0f}원")
    st.write(f"선형회귀 모델 MAE: {모델MAE:,.0f}원")

    st.subheader("모델이 데이터에서 찾은 규칙")
    st.write(f"기본 가격(절편): {모델.intercept_:,.0f}원")
    st.write(f"사용개월 1개월 증가: {모델.coef_[0]:+,.0f}원")
    st.write(f"박스가 있으면: {모델.coef_[1]:+,.0f}원")
    st.write(f"색상번호 1 증가: {모델.coef_[2]:+,.0f}원")

    st.write("MAE는 예측한 가격과 실제 가격이 평균적으로 몇 원 차이 나는지 알려 줍니다.")

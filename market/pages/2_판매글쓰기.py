import streamlit as st

from 공통 import (
    DB연결,
    로그인확인,
    모델학습,
    적정가격예측,
)

st.set_page_config(page_title="판매글 쓰기", page_icon="✍️")
연결, 마우스 = DB연결()
회원 = 로그인확인()

if 회원 is not None:
    st.title("판매글 쓰기")

    제목 = st.text_input("제목")
    내용 = st.text_area("내용")
    사용개월 = st.slider("사용개월", 0, 36, 6)
    박스 = st.selectbox("구매 당시 박스", ["있음", "없음"])
    if 박스 == "있음":
        박스여부 = 1
    else:
        박스여부 = 0

    색상번호 = st.selectbox("색상번호 (1 화이트, 2 블랙, 3 실버, 4 네이비, 5 핑크)", [1, 2, 3, 4, 5])
    가격 = st.number_input("판매 가격 (1,000원 단위)", min_value=1_000, value=100_000, step=1_000)

    모델, 베이스라인MAE, 모델MAE = 모델학습(연결)
    AI가격 = 적정가격예측(모델, 사용개월, 박스여부, 색상번호)
    st.write(f"AI 적정 가격: **{AI가격:,}원**")
    st.caption("사용기간, 박스 여부, 색상을 바꾸면 추천 가격도 바뀝니다.")

    if st.button("판매글 등록"):

        if 제목.strip() == "" or 내용.strip() == "":
            st.warning("제목과 내용을 입력하세요.")
        else:
            마우스.execute(
                """INSERT INTO 판매글
                   (회원번호, 제목, 내용, 사용개월, 박스여부, 색상번호, 가격, 예측가격)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    회원[0], 제목.strip(), 내용.strip(), int(사용개월),
                    int(박스여부), int(색상번호), int(가격), int(AI가격),
                ),
            )

            연결.commit()
            st.success("판매글을 등록했어요.")
            st.switch_page("pages/1_판매글목록.py")

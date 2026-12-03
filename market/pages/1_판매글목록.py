import streamlit as st

from 공통 import DB연결, 로그인확인, 판정하기

# 페이지 탭 제목과 아이콘을 정합니다.
st.set_page_config(page_title="판매글 목록", page_icon="🎧")
# 데이터베이스에 연결하고, 로그인 회원이 있는지 확인합니다.
연결, 마우스 = DB연결()
회원 = 로그인확인()

if 회원 is not None:
    st.title("판매글 목록")

    마우스.execute("""
        SELECT 판매글.글번호, 판매글.제목, 판매글.가격, 판매글.예측가격,
               회원.이름, 판매글.상태, 판매글.작성시간,
               COUNT(찜.찜번호)
        FROM 판매글
        JOIN 회원 ON 판매글.회원번호 = 회원.회원번호
        LEFT JOIN 찜 ON 판매글.글번호 = 찜.글번호
        GROUP BY 판매글.글번호
        ORDER BY 판매글.작성시간 DESC, 판매글.글번호 DESC
    """)

    글목록 = 마우스.fetchall()

    if len(글목록) == 0:
        st.info("아직 판매글이 없어요. 판매글 쓰기에서 첫 글을 올려 보세요.")

    for 글 in 글목록:

        글번호 = 글[0]
        제목 = 글[1]
        가격 = 글[2]
        예측가격 = 글[3]
        판매자이름 = 글[4]
        상태 = 글[5]
        작성시간 = 글[6]
        찜수 = 글[7]

        if 상태 == "판매완료":
            st.subheader("[판매완료] " + 제목)
        else:
            st.subheader(제목)
        st.write(f"가격: {가격:,}원")
        st.write(f"판매자: {판매자이름} · 상태: {상태} · 찜: {찜수}개")
        st.write(f"AI 가격 판정: {판정하기(가격, 예측가격)}")
        st.caption(f"작성 시간: {작성시간}")

        if st.button("보기", key=f"보기_{글번호}"):
            st.session_state["선택글"] = 글번호
            st.switch_page("pages/3_판매글상세.py")

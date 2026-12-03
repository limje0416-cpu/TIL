import sqlite3 as db

import streamlit as st

from 공통 import DB연결

st.set_page_config(page_title="이어폰 마켓", page_icon="🎧")
연결, 마우스 = DB연결()

st.title("중고 이어폰 마켓")
st.write("회원가입 후 로그인해서 판매글을 구경해 보세요.")

로그인탭, 가입탭 = st.tabs(["로그인", "회원가입"])

with 로그인탭:
    아이디 = st.text_input("아이디", key="로그인아이디").strip()
    비밀번호 = st.text_input("비밀번호", type="password", key="로그인비밀번호")

    if st.button("로그인"):
        마우스.execute(
            """SELECT 회원번호, 아이디, 이름
               FROM 회원
               WHERE 아이디 = ? AND 비밀번호 = ?""",
            (아이디, 비밀번호),
        )
        회원 = 마우스.fetchone()

        if 회원 is None:
            st.warning("아이디 또는 비밀번호를 확인하세요.")
        else:
            st.session_state["회원"] = 회원
            st.success(f"{회원[2]}님, 로그인했습니다.")
            st.switch_page("pages/1_판매글목록.py")

with 가입탭:
    새아이디 = st.text_input("사용할 아이디", key="가입아이디").strip()
    새비밀번호 = st.text_input("비밀번호", type="password", key="가입비밀번호")
    이름 = st.text_input("이름", key="가입이름").strip()

    if st.button("회원가입"):
        if 새아이디 == "" or 새비밀번호 == "" or 이름 == "":
            st.warning("아이디, 비밀번호, 이름을 모두 입력하세요.")
        else:
            try:
                마우스.execute(
                    """INSERT INTO 회원 (아이디, 비밀번호, 이름)
                       VALUES (?, ?, ?)""",
                    (새아이디, 새비밀번호, 이름),
                )
                연결.commit()
                st.success("가입했어요. 로그인 탭에서 로그인해 주세요.")
            except db.IntegrityError:
                st.error("이미 있는 아이디입니다.")

st.caption("수업에서 배운 SQLite와 Streamlit으로 만든 학습용 앱입니다.")

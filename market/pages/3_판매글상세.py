import streamlit as st

from 공통 import DB연결, 로그인확인, 판정하기

st.set_page_config(page_title="판매글 상세", page_icon="🔎")
연결, 마우스 = DB연결()
회원 = 로그인확인()

if 회원 is not None:

    글번호 = st.session_state.get("선택글")

    if 글번호 is None:
        st.warning("목록에서 먼저 판매글을 선택해 주세요.")
        st.page_link("pages/1_판매글목록.py", label="판매글 목록으로")
    else:
        마우스.execute(
            """SELECT 판매글.글번호, 판매글.회원번호, 판매글.제목,
                      판매글.내용, 판매글.사용개월, 판매글.박스여부,
                      판매글.색상번호, 판매글.가격, 판매글.예측가격,
                      판매글.상태, 판매글.작성시간, 회원.이름
               FROM 판매글
               JOIN 회원 ON 판매글.회원번호 = 회원.회원번호
               WHERE 판매글.글번호 = ?""",
            (글번호,),
        )
        글 = 마우스.fetchone()

        if 글 is None:
            st.error("판매글을 찾을 수 없어요.")
        else:
            글번호 = 글[0]
            판매자번호 = 글[1]
            제목 = 글[2]
            내용 = 글[3]
            사용개월 = 글[4]
            박스여부 = 글[5]
            색상번호 = 글[6]
            가격 = 글[7]
            예측가격 = 글[8]
            상태 = 글[9]
            작성시간 = 글[10]
            판매자이름 = 글[11]

            st.title(제목)
            st.write(f"판매자: {판매자이름} · 작성 시간: {작성시간}")
            st.write(f"가격: {가격:,}원")
            st.write(f"AI 적정 가격: {예측가격:,}원")
            st.write(f"가격 판정: {판정하기(가격, 예측가격)}")
            st.write(f"사용 기간: {사용개월}개월")
            st.write(f"박스: {'있음' if 박스여부 == 1 else '없음'}")
            st.write(f"색상번호: {색상번호}")
            st.write(내용)

            if 판매자번호 == 회원[0]:
                st.subheader("내 판매글 관리")
                수정가격 = st.number_input(
                    "판매 가격 수정", min_value=1_000, value=int(가격), step=1_000
                )
                새상태 = st.selectbox(
                    "판매 상태", ["판매중", "예약중", "판매완료"],
                    index=["판매중", "예약중", "판매완료"].index(상태),
                )

                if st.button("변경 저장"):
                    마우스.execute(
                        """UPDATE 판매글
                           SET 가격 = ?, 상태 = ?
                           WHERE 글번호 = ? AND 회원번호 = ?""",
                        (int(수정가격), 새상태, 글번호, 회원[0]),
                    )
                    연결.commit()
                    st.success("수정 내용을 저장했어요.")
                    st.rerun()

                if st.button("판매글 삭제"):
                    마우스.execute("DELETE FROM 찜 WHERE 글번호 = ?", (글번호,))
                    마우스.execute(
                        "DELETE FROM 판매글 WHERE 글번호 = ? AND 회원번호 = ?",
                        (글번호, 회원[0]),
                    )
                    연결.commit()
                    st.session_state["선택글"] = None
                    st.switch_page("pages/1_판매글목록.py")
            else:
                마우스.execute(
                    "SELECT 찜번호 FROM 찜 WHERE 회원번호 = ? AND 글번호 = ?",
                    (회원[0], 글번호),
                )
                찜 = 마우스.fetchone()

                if 상태 == "판매완료":
                    st.info("판매완료된 글은 찜할 수 없어요.")
                elif 찜 is None:
                    if st.button("찜하기"):
                        마우스.execute(
                            "INSERT INTO 찜 (회원번호, 글번호) VALUES (?, ?)",
                            (회원[0], 글번호),
                        )
                        연결.commit()
                        st.rerun()
                else:
                    if st.button("찜 취소"):
                        마우스.execute(
                            "DELETE FROM 찜 WHERE 회원번호 = ? AND 글번호 = ?",
                            (회원[0], 글번호),
                        )
                        연결.commit()
                        st.rerun()

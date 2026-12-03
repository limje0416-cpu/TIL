import sqlite3 as db
import pandas as pd
import streamlit as st
# 선형회귀 모델, 오차 계산, 공부/시험 데이터 나누기 도구입니다.
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split

# 모델 입력 X로 사용할 열 이름입니다. y는 맞힐 가격 열입니다.
입력열 = ["사용개월", "박스여부", "색상번호"]

def DB연결():
    연결 = db.connect("마켓.db")
    마우스 = 연결.cursor()
    마우스.execute("PRAGMA foreign_keys = ON")

    마우스.execute("""
        CREATE TABLE IF NOT EXISTS 회원 (
            회원번호 INTEGER PRIMARY KEY AUTOINCREMENT,
            아이디 TEXT NOT NULL UNIQUE,
            비밀번호 TEXT NOT NULL,
            이름 TEXT NOT NULL
        )
    """)

    마우스.execute("""
        CREATE TABLE IF NOT EXISTS 판매글 (
            글번호 INTEGER PRIMARY KEY AUTOINCREMENT,
            회원번호 INTEGER NOT NULL,
            제목 TEXT NOT NULL CHECK (length(trim(제목)) > 0),
            내용 TEXT NOT NULL CHECK (length(trim(내용)) > 0),
            사용개월 INTEGER NOT NULL CHECK (사용개월 BETWEEN 0 AND 36),
            박스여부 INTEGER NOT NULL CHECK (박스여부 IN (0, 1)),
            색상번호 INTEGER NOT NULL CHECK (색상번호 BETWEEN 1 AND 5),
            가격 INTEGER NOT NULL CHECK (가격 > 0),
            예측가격 INTEGER NOT NULL CHECK (예측가격 > 0),
            상태 TEXT NOT NULL DEFAULT '판매중'
                CHECK (상태 IN ('판매중', '예약중', '판매완료')),
            작성시간 TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
            FOREIGN KEY (회원번호) REFERENCES 회원(회원번호)
        )
    """)

    마우스.execute("""
        CREATE TABLE IF NOT EXISTS 찜 (
            찜번호 INTEGER PRIMARY KEY AUTOINCREMENT,
            회원번호 INTEGER NOT NULL,
            글번호 INTEGER NOT NULL,
            찜한시간 TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
            FOREIGN KEY (회원번호) REFERENCES 회원(회원번호),
            FOREIGN KEY (글번호) REFERENCES 판매글(글번호),
            UNIQUE (회원번호, 글번호)
        )
    """)

    마우스.execute("""
        CREATE TABLE IF NOT EXISTS 시세 (
            번호 INTEGER PRIMARY KEY AUTOINCREMENT,
            사용개월 INTEGER NOT NULL CHECK (사용개월 BETWEEN 0 AND 36),
            박스여부 INTEGER NOT NULL CHECK (박스여부 IN (0, 1)),
            색상번호 INTEGER NOT NULL CHECK (색상번호 BETWEEN 1 AND 5),
            가격 INTEGER NOT NULL CHECK (가격 > 0)
        )
    """)

    if 마우스.execute("SELECT COUNT(*) FROM 시세").fetchone()[0] == 0:
        시세표 = pd.read_csv("시세데이터.csv")

        for 번호 in range(len(시세표)):
            마우스.execute(
                """INSERT INTO 시세 (사용개월, 박스여부, 색상번호, 가격)
                   VALUES (?, ?, ?, ?)""",
                (
                    int(시세표.loc[번호, "사용개월"]),
                    int(시세표.loc[번호, "박스여부"]),
                    int(시세표.loc[번호, "색상번호"]),
                    int(시세표.loc[번호, "가격"]),
                ),
            )
    연결.commit()
    return 연결, 마우스


def 로그인확인():
    회원 = st.session_state.get("회원")
    if 회원 is None:
        st.warning("로그인부터 하세요.")
        st.page_link("main.py", label="로그인 페이지로 가기", icon="🔐")
    return 회원


def 모델학습(연결):
    시세표 = pd.read_sql(
        "SELECT 번호, 사용개월, 박스여부, 색상번호, 가격 FROM 시세 ORDER BY 번호 ASC",
        연결,
    )
    X = 시세표[입력열]
    y = 시세표["가격"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    베이스라인예측 = [y_train.mean()] * len(y_test)
    베이스라인MAE = mean_absolute_error(y_test, 베이스라인예측)

    모델 = LinearRegression()
    모델.fit(X_train, y_train)
    모델예측 = 모델.predict(X_test)
    모델MAE = mean_absolute_error(y_test, 모델예측)
    return 모델, float(베이스라인MAE), float(모델MAE)


def 적정가격예측(모델, 사용개월, 박스여부, 색상번호):
    입력 = pd.DataFrame(
        [[int(사용개월), int(박스여부), int(색상번호)]], columns=입력열
    )
    예측값 = float(모델.predict(입력)[0])
    예측가격 = int(round(예측값, -3))
    if 예측가격 < 10_000:
        예측가격 = 10_000
    return 예측가격


def 판정하기(가격, 예측가격):
    if 예측가격 <= 0:
        return "판정할 수 없음 (예측가격 오류)"
    차이율 = (int(가격) - int(예측가격)) / int(예측가격)

    if 차이율 >= 0.10:
        결과 = "비쌈"
    elif 차이율 <= -0.10:
        결과 = "저렴"
    else:
        결과 = "적정"

    return f"{결과} ({차이율:+.1%})"

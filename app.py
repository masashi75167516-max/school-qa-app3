import datetime
from PIL import Image
import streamlit as st

# ページの初期設定
st.set_page_config(page_title="学内質問箱", page_icon="🏫", layout="centered")

# アプリ起動中のデータ保持用（※再起動するとリセットされます）
if "questions" not in st.session_state:
    st.session_state.questions = []

st.title("🏫 倉高知恵袋")
st.write("授業中の疑問をテキストや画像で投稿しよう！先生や友達が答えてくれます。")

# ==========================================
# 1. 質問の投稿エリア
# ==========================================
with st.form("question_form", clear_on_submit=True):
    st.subheader("🔍 質問を投稿する")
    user_name = st.text_input("名前（ニックネーム可）", placeholder="例：山田 太郎")
    text_content = st.text_area(
        "分からない内容・質問", placeholder="例：この数式の展開が分かりません。"
    )
    uploaded_file = st.file_uploader(
        "ノートや教科書の画像（任意）", type=["png", "jpg", "jpeg"]
    )

    submitted = st.form_submit_button("質問を投稿する")

    if submitted:
        if not text_content:
            st.error("質問内容は必ず入力してください。")
        else:
            # 画像の読み込み処理
            image_data = None
            if uploaded_file is not None:
                image_data = Image.open(uploaded_file)

            # 新しい質問データを追加
            new_q = {
                "id": len(st.session_state.questions),
                "name": user_name if user_name else "匿名希望の生徒",
                "content": text_content,
                "image": image_data,
                "date": datetime.datetime.now().strftime("%m/%d %H:%M"),
                "answers": [],
            }
            st.session_state.questions.append(new_q)
            st.success("質問を投稿しました！")

st.write("---")

# ==========================================
# 2. 質問の一覧＆回答エリア
# ==========================================
st.subheader("📌 タイムライン（新しい順）")

if not st.session_state.questions:
    st.info("現在、質問はありません。最初の質問を投稿してみましょう！")
else:
    # 最新の投稿が上に来るように逆順で表示
    for q in reversed(st.session_state.questions):
        with st.card() if hasattr(st, "card") else st.container():
            # 質問ヘッダー
            st.markdown(f"### ❓ {q['content']}")
            st.caption(f"👤 投稿者: {q['name']} | 🕒 {q['date']}")

            # 添付画像があれば表示
            if q["image"] is not None:
                st.image(q["image"], caption="添付画像", use_container_width=True)

            # 回答の表示
            if q["answers"]:
                st.markdown("**【みんなからの回答】**")
                for ans in q["answers"]:
                    st.info(
                        f"💬 **{ans['name']}** より:\n\n{ans['content']}  \n*( {ans['date']} )*"
                    )

            # 回答入力フォーム（折りたたみ式）
            with st.expander("💡 この質問に回答する"):
                with st.form(key=f"ans_form_{q['id']}", clear_on_submit=True):
                    ans_name = st.text_input(
                        "あなたの名前",
                        key=f"ans_name_{q['id']}",
                        placeholder="〇〇先生、生徒Aなど",
                    )
                    ans_content = st.text_area(
                        "回答・ヒント", key=f"ans_content_{q['id']}"
                    )
                    ans_submitted = st.form_submit_button("回答を送信")

                    if ans_submitted:
                        if ans_content:
                            new_ans = {
                                "name": ans_name if ans_name else "匿名希望",
                                "content": ans_content,
                                "date": datetime.datetime.now().strftime(
                                    "%m/%d %H:%M"
                                ),
                            }
                            q["answers"].append(new_ans)
                            st.toast("回答を追加しました！")
                            st.rerun()  # 画面を更新して即座に反映
                        else:
                            st.error("回答を入力してください。")

        st.write("---")

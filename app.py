import json
import os
import secrets

import streamlit as st

import llm
import store
import ui

USER_LIMIT = 5      # generations per user per day
GUEST_LIMIT = 2     # per demo visitor per day
GUEST_TOTAL = 20    # all demo visitors together per day (protects your API budget)

st.set_page_config(page_title="StudyAgent", page_icon="🌿", layout="centered")
ui.inject()


@st.cache_resource
def get_db():
    return store.connect()


db = get_db()


def login_screen():
    log_tab, sign_tab, demo_tab = st.tabs(["Log in", "Sign up", "Try demo"])
    with log_tab:
        name = st.text_input("Username", key="li_name")
        pw = st.text_input("Password", type="password", key="li_pw")
        if st.button("Log in"):
            if store.check_user(db, name.strip().lower(), pw):
                st.session_state.user = name.strip().lower()
                st.session_state.guest = False
                st.rerun()
            st.error("Wrong username or password.")
    with sign_tab:
        code = os.getenv("INVITE_CODE")
        if not code:
            st.info("Sign-ups are closed right now.")
        else:
            name = st.text_input("Choose a username", key="su_name")
            pw = st.text_input("Choose a password (6+ characters)", type="password", key="su_pw")
            invite = st.text_input("Invite code", key="su_code")
            if st.button("Create account"):
                if invite != code:
                    st.error("Wrong invite code.")
                elif not name.strip().isalnum() or len(pw) < 6:
                    st.error("Username: letters/numbers only. Password: at least 6 characters.")
                elif store.create_user(db, name.strip().lower(), pw):
                    st.success("Account created. Now log in.")
                else:
                    st.error("That username is taken.")
    with demo_tab:
        st.write("Look around without an account. Demo data is temporary and generation is limited.")
        if st.button("Start demo"):
            st.session_state.user = "guest-" + secrets.token_hex(4)
            st.session_state.guest = True
            st.rerun()


user = st.session_state.get("user")
if not user:
    login_screen()
    st.stop()

guest = st.session_state.get("guest", False)
limit = GUEST_LIMIT if guest else USER_LIMIT
left = max(0, limit - store.used_today(db, user))
top, out = st.columns([4, 1])
top.caption(f"{'Demo visitor' if guest else user} · {left} generation(s) left today")
if out.button("Log out"):
    st.session_state.clear()
    st.rerun()

add_tab, revise_tab, stats_tab = st.tabs(["🌱 Add notes", "🌙 Revise", "🍃 Weak topics"])

with add_tab:
    pdf = st.file_uploader("PDF notes (first 10 pages are used)", type="pdf")
    if pdf and st.button("Generate"):
        guests_today = store.used_today(db, "_guests")
        if left <= 0:
            st.warning("You've used today's generations. Come back tomorrow.")
        elif guest and guests_today >= GUEST_TOTAL:
            st.warning("The demo is at its daily limit. Please try again tomorrow.")
        else:
            try:
                text = llm.read_pdf(pdf)
            except Exception:
                text = ""
            if not text.strip():
                st.error("No text found. Scanned PDFs need OCR.")
            else:
                try:
                    with st.spinner("Generating and validating..."):
                        items, rejected = llm.build(text, store.questions(db, user))
                except Exception:
                    st.error("Something went wrong while generating. Please try again in a minute.")
                    st.stop()
                store.add(db, user, items)
                store.bump(db, user, *(["_guests"] if guest else []))
                st.success(f"Saved {len(items)} items")
                st.write("Rejected:", rejected)

with revise_tab:
    if "current" not in st.session_state:
        cards = store.due_cards(db, user)
        st.session_state.current = dict(cards[0]) if cards else None
    card = st.session_state.current

    def grade(quality):
        store.review(db, user, card["id"], quality)
        del st.session_state.current

    if card is None:
        st.info("Nothing due today. Come back tomorrow, or add new notes.")
        st.button("Refresh", on_click=lambda: st.session_state.pop("current"))
    else:
        key = f"{card['id']}-{card['reps']}-{card['due']}"
        with st.container(border=True):
            kind = "Multiple choice" if card["kind"] == "mcq" else "Flashcard"
            st.markdown(ui.chip(card["topic"]) + " " + ui.chip(kind, lavender=True), unsafe_allow_html=True)
            st.markdown(ui.question(card["question"]), unsafe_allow_html=True)
            if card["kind"] == "mcq":
                choice = st.radio("Options", json.loads(card["options"]), index=None,
                                  key="r" + key, label_visibility="collapsed")
                if choice:
                    right = choice == card["answer"]
                    (st.success if right else st.error)(f"Answer: {card['answer']}")
                    st.markdown(ui.quote(card["quote"]), unsafe_allow_html=True)
                    st.button("Next", on_click=grade, args=(4 if right else 2,))
            elif st.toggle("Show answer", key="t" + key):
                st.success(card["answer"])
                st.markdown(ui.quote(card["quote"]), unsafe_allow_html=True)
                for col, (label, q) in zip(st.columns(3), [("Forgot", 1), ("Hard", 3), ("Easy", 5)]):
                    col.button(label, on_click=grade, args=(q,), use_container_width=True)

with stats_tab:
    stats = store.topic_stats(db, user)
    if stats:
        st.dataframe(stats)
    else:
        st.info("Revise a few cards first.")

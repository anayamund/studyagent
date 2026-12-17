import llm
import store

SRC = "A router forwards packets between different networks using IP addresses."


def item(**kw):
    base = dict(kind="flashcard", topic="Routing", question="What does a router do?",
                answer="Forwards packets", options=[], source_quote=SRC)
    return llm.Item(**{**base, **kw})


def test_validation():
    assert llm.cheap_check(item(), SRC, []) is None
    assert llm.cheap_check(item(), SRC, ["What does a router do"]) == "duplicate"
    assert "unsupported" in llm.cheap_check(item(source_quote="Switches use MAC addresses only"), SRC, [])


def test_sm2():
    assert store.sm2(0, 0, 2.5, 5)[:2] == (1, 1)
    assert store.sm2(1, 1, 2.5, 4)[:2] == (2, 6)
    assert store.sm2(3, 15, 2.5, 1)[:2] == (0, 1)


def test_weak_topic_first():
    db = store.connect(":memory:")
    store.add(db, "u", [item(topic="strong"), item(topic="weak")])
    store.review(db, "u", 1, 5)
    store.review(db, "u", 2, 1)
    assert store.topic_stats(db, "u")[0]["topic"] == "weak"


def test_users_are_separate():
    db = store.connect(":memory:")
    store.add(db, "a", [item()])
    assert len(store.due_cards(db, "a")) == 1
    assert store.due_cards(db, "b") == []
    store.review(db, "b", 1, 1)           # b cannot touch a's card
    assert store.topic_stats(db, "a") == []


def test_accounts_and_limits():
    db = store.connect(":memory:")
    assert store.create_user(db, "anaya", "secret1")
    assert not store.create_user(db, "anaya", "other")
    assert store.check_user(db, "anaya", "secret1")
    assert not store.check_user(db, "anaya", "wrong")
    store.bump(db, "anaya", "_guests")
    store.bump(db, "anaya")
    assert store.used_today(db, "anaya") == 2 and store.used_today(db, "_guests") == 1

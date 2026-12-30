import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bot import answer, detect_intent, load_shop, looks_like_order

SHOP = load_shop()


def test_price_in_three_languages():
    assert "850" in answer("দাম কত?", SHOP)
    assert "850" in answer("dam koto", SHOP)
    assert "850" in answer("price please", SHOP)


def test_delivery_and_payment():
    assert "60" in answer("delivery charge koto", SHOP)
    assert "Cash on Delivery" in answer("bkash ache?", SHOP)


def test_order_detection():
    assert looks_like_order("Rahim, 01712345678, Mirpur Dhaka")
    assert not looks_like_order("dam koto")
    assert "অর্ডার পেয়েছি" in answer("Rahim 01712345678 Mirpur", SHOP)


def test_unknown_gets_safe_reply():
    assert detect_intent("xyzabc") is None
    assert "price" in answer("xyzabc", SHOP)

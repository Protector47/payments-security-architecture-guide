import pytest

from paysec.state import Payment, TRANSITIONS, TransitionError


def test_happy_path():
    p = Payment("p1", 1000)
    p.authorize(); p.capture(); p.refund(400); p.refund(600)
    assert p.state == "refunded" and p.refunded_minor == 1000


def test_refund_before_capture_blocked():
    p = Payment("p1", 1000)
    p.authorize()
    with pytest.raises(TransitionError):
        p.refund(100)


def test_double_capture_blocked():
    p = Payment("p1", 1000)
    p.authorize(); p.capture()
    with pytest.raises(TransitionError):
        p.capture()


def test_over_refund_blocked():
    p = Payment("p1", 1000)
    p.authorize(); p.capture(800)
    with pytest.raises(TransitionError):
        p.refund(801)


def test_capture_more_than_authorized_blocked():
    p = Payment("p1", 1000)
    p.authorize()
    with pytest.raises(TransitionError):
        p.capture(1001)


@pytest.mark.parametrize("amt", [0, -1])
def test_non_positive_refund_blocked(amt):
    p = Payment("p1", 1000)
    p.authorize(); p.capture()
    with pytest.raises(TransitionError):
        p.refund(amt)


def test_failed_is_terminal():
    p = Payment("p1", 1000)
    p.fail()
    with pytest.raises(TransitionError):
        p.authorize()


def test_table_targets_are_known_states():
    for src, dsts in TRANSITIONS.items():
        assert dsts <= set(TRANSITIONS), src

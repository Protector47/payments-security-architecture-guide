import pytest

from paysec.masking import luhn_ok, mask_pan, scrub


def test_luhn():
    assert luhn_ok("4111111111111111")
    assert not luhn_ok("4111111111111112")


def test_mask_defaults_to_last_four():
    assert mask_pan("4111 1111 1111 1111") == "************1111"


def test_mask_bin_capped_at_six():
    assert mask_pan("5555555555554444", keep_first=8) == "555555******4444"


def test_mask_rejects_short():
    with pytest.raises(ValueError):
        mask_pan("1234")


def test_scrub_masks_valid_pans_only():
    line = "card=4111-1111-1111-1111 order=1234567890123 ref=5555555555554444"
    out = scrub(line)
    assert "4111-1111-1111-1111" not in out and "5555555555554444" not in out
    assert "[PAN:************1111]" in out
    assert "order=1234567890123" in out  # not Luhn valid, left alone

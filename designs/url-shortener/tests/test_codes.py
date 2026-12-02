import pytest

from shortener.codes import InvalidCode, decode_b62_code, get_b62_code


@pytest.mark.parametrize("num", [0, 1, 61, 62, 125, 3844, 62**6, 62**7 - 1, 123456789])
def test_round_trip(num):
    assert decode_b62_code(get_b62_code(num)) == num


@pytest.mark.parametrize(
    "num, code",
    [(0, "0"), (61, "Z"), (62, "10"), (125, "21"), (3844, "100"), (62**6, "1000000"), (62**7 - 1, "ZZZZZZZ")],
)
def test_known_values(num, code):
    assert get_b62_code(num) == code


def test_sequence_start_gives_seven_chars():
    assert len(get_b62_code(56800235584)) == 7


def test_negative_rejected():
    with pytest.raises(ValueError):
        get_b62_code(-1)


@pytest.mark.parametrize("bad", ["", "abc-1", "héllo", "a b"])
def test_invalid_code_rejected(bad):
    with pytest.raises(InvalidCode):
        decode_b62_code(bad)

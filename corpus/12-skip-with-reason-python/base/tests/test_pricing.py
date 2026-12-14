from pricing import discounted, legacy_export


def test_discount():
    assert discounted(100) == 90


def test_legacy_export():
    assert legacy_export() == 'legacy'

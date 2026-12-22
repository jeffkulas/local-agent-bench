from semverx.ranges import compare


def test_compare_simple():
    assert compare("1.0.0", "2.0.0") == -1

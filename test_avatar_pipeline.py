from avatar_pipeline import avatar_state_for


def test_admin_without_avatar_is_blocked_until_upload():
    assert avatar_state_for("admin", False) == "avatar_required"
    assert avatar_state_for("admin", True) == "avatar_ready"
    assert avatar_state_for("member", False) == "avatar_pending"

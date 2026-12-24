"""Regression tests for privileged Telegram bot command authorization."""

from types import SimpleNamespace
from unittest.mock import patch

import bot


def make_message(user_id, chat_type="private"):
    return SimpleNamespace(
        from_user=SimpleNamespace(id=user_id),
        chat=SimpleNamespace(type=chat_type),
    )


def test_admin_command_allowed_for_configured_admin_in_private_chat():
    with patch.object(bot, "ADMIN_IDS", {12345}):
        assert bot.is_admin_message(make_message(12345))


def test_admin_command_rejected_for_configured_admin_in_group_chat():
    with patch.object(bot, "ADMIN_IDS", {12345}):
        assert not bot.is_admin_message(make_message(12345, "group"))


def test_assign_policy_allows_configured_admin_in_group_chat():
    with patch.object(bot, "ADMIN_IDS", {12345}):
        assert bot.is_admin_message(make_message(12345, "group"), allow_groups=True)


def test_assign_policy_allows_configured_admin_in_supergroup():
    with patch.object(bot, "ADMIN_IDS", {12345}):
        assert bot.is_admin_message(make_message(12345, "supergroup"), allow_groups=True)


def test_assign_policy_still_rejects_non_admin_in_group_chat():
    with patch.object(bot, "ADMIN_IDS", {12345}):
        assert not bot.is_admin_message(make_message(54321, "group"), allow_groups=True)


def test_admin_command_rejected_for_non_admin_in_private_chat():
    with patch.object(bot, "ADMIN_IDS", {12345}):
        assert not bot.is_admin_message(make_message(54321))


def test_admin_command_rejected_when_sender_is_missing():
    message = SimpleNamespace(from_user=None, chat=SimpleNamespace(type="private"))
    with patch.object(bot, "ADMIN_IDS", {12345}):
        assert not bot.is_admin_message(message)

"""The hiring inbox is told about new applications, and mail failure stays contained."""

from unittest.mock import AsyncMock, patch

import pytest

from app.routes.applications import notify_new_application

pytestmark = pytest.mark.asyncio


async def test_sends_role_and_name_to_the_hiring_inbox():
    with patch("app.routes.applications.send_email", new=AsyncMock()) as send:
        await notify_new_application("Senior\nBackend Engineer", "Jane Doe", "abc", "2026-01-01T00:00:00")

    to, subject, body = send.await_args.args
    assert to == "career@aivory.uk"
    assert subject == "New application: Senior Backend Engineer"
    assert "Jane Doe" in body and "abc" in body


async def test_mail_failure_is_swallowed():
    with patch("app.routes.applications.send_email", new=AsyncMock(side_effect=RuntimeError("smtp down"))):
        await notify_new_application("Role", "Jane", "abc", "now")


async def test_empty_recipient_turns_it_off():
    with patch("app.routes.applications.settings.careers_notify_email", ""), patch(
        "app.routes.applications.send_email", new=AsyncMock()
    ) as send:
        await notify_new_application("Role", "Jane", "abc", "now")
    send.assert_not_awaited()

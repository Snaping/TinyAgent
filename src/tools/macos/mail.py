"""Mail tools.

These tools pass the provided ``context`` straight through as the email body; the
legacy LLM body-composition sub-agent is part of the legacy pipeline, not the
modular tool layer.
"""
from __future__ import annotations

from src.tools.macos._helpers import (
    MacOSTool,
    as_list,
    ensure_email_formatting,
    ensure_file_paths,
)
from src.tools.registry import register_tool


@register_tool
class ComposeNewEmailTool(MacOSTool):
    """compose_new_email(recipients: list[str], cc: list[str], subject: str, context: str, attachments: list[str]) -> str
     - Composes a new email and returns the status of the email composition.
     - The recipients and cc parameters can be a single email or a list of emails.
     - The attachments parameter can be a single file path or a list of file paths.
     - The context parameter is used as the body of the email.
    """

    async def arun(
        self,
        recipients: list[str],
        cc: list[str],
        subject: str,
        context: str,
        attachments: list[str],
    ) -> str:
        adapter = self._get_adapter()
        return adapter.mail.compose_email(
            recipients=ensure_email_formatting(as_list(recipients), adapter),
            cc=ensure_email_formatting(as_list(cc), adapter),
            subject=subject,
            content=context,
            attachments=ensure_file_paths(as_list(attachments), adapter),
        )


@register_tool
class ReplyToEmailTool(MacOSTool):
    """reply_to_email(cc: list[str], context: str, attachments: list[str]) -> str
     - Replies to the currently selected email in Mail with the given content.
     - The cc parameter can be a single email or a list of emails.
     - The attachments parameter can be a single file path or a list of file paths.
     - The context parameter is used as the body of the reply.
    """

    async def arun(
        self,
        cc: list[str],
        context: str,
        attachments: list[str],
    ) -> str:
        adapter = self._get_adapter()
        return adapter.mail.reply_to_email(
            cc=ensure_email_formatting(as_list(cc), adapter),
            content=context,
            attachments=ensure_file_paths(as_list(attachments), adapter),
        )


@register_tool
class ForwardEmailTool(MacOSTool):
    """forward_email(recipients: list[str], cc: list[str], context: str, attachments: list[str]) -> str
     - Forwards the currently selected email in Mail.
     - The recipients and cc parameters can be a single email or a list of emails.
     - The attachments parameter can be a single file path or a list of file paths.
    """

    async def arun(
        self,
        recipients: list[str],
        cc: list[str],
        context: str,
        attachments: list[str],
    ) -> str:
        adapter = self._get_adapter()
        return adapter.mail.forward_email(
            recipients=ensure_email_formatting(as_list(recipients), adapter),
            cc=ensure_email_formatting(as_list(cc), adapter),
            attachments=ensure_file_paths(as_list(attachments), adapter),
        )

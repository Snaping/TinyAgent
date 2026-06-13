"""MacOS Mail tools using AppleScript."""
from __future__ import annotations

import subprocess
from typing import ClassVar, Optional

from src.tools.base import BaseTool
from src.tools.registry import register_tool
from src.tools.macos.apple_script_runner import ensure_macos, run_applescript


class MacOSMailService:
    """MacOS implementation of IMailService using AppleScript."""

    def __init__(self) -> None:
        self.mail_app = "Mail"

    def compose_email(
        self,
        recipients: list[str],
        subject: str,
        content: str,
        attachments: list[str],
        cc: list[str],
    ) -> str:
        if not ensure_macos():
            return "This method is only supported on MacOS"

        recipients_list = self._format_email_addresses(recipients)
        cc_list = self._format_email_addresses(cc)
        attachments_str = self._format_attachments(attachments)
        content = content.replace('"', '\\"').replace("'", "\u2019")

        script = f"""
        tell application "{self.mail_app}"
            set newMessage to make new outgoing message with properties {{subject:"{subject}", content:"{content}" & return & return}}
            tell newMessage
                repeat with address in {recipients_list}
                    make new to recipient at end of to recipients with properties {{address:address}}
                end repeat
                repeat with address in {cc_list}
                    make new cc recipient at end of cc recipients with properties {{address:address}}
                end repeat
                {attachments_str}
            end tell
            activate
        end tell
        """
        try:
            run_applescript(script)
            return "New email composed successfully with attachments and cc."
        except subprocess.CalledProcessError as e:
            return str(e)

    def reply_to_email(self, content: str, cc: list[str], attachments: list[str]) -> str:
        if not ensure_macos():
            return "This method is only supported on MacOS"

        cc_list = self._format_email_addresses(cc)
        attachments_str = self._format_attachments(attachments)
        content = content.replace('"', '\\"').replace("'", "\u2019")

        script = f"""
        tell application "{self.mail_app}"
            activate
            set selectedMessages to selected messages of message viewer 1
            if (count of selectedMessages) < 1 then
                return "No message selected."
            else
                set theMessage to item 1 of selectedMessages
                set theReply to reply theMessage opening window yes
                tell theReply
                    repeat with address in {cc_list}
                        make new cc recipient at end of cc recipients with properties {{address:address}}
                    end repeat
                    set content to "{content}"
                    {attachments_str}
                end tell
            end if
        end tell
        """
        try:
            run_applescript(script)
            return "Replied to the selected email successfully."
        except subprocess.CalledProcessError:
            return "An email has to be viewed in Mail to reply to it."

    def forward_email(
        self, recipients: list[str], cc: list[str], attachments: list[str]
    ) -> str:
        if not ensure_macos():
            return "This method is only supported on MacOS"

        recipients_list = self._format_email_addresses(recipients)
        cc_list = self._format_email_addresses(cc)
        attachments_str = self._format_attachments(attachments)

        script = f"""
        tell application "{self.mail_app}"
            activate
            set selectedMessages to selected messages of message viewer 1
            if (count of selectedMessages) < 1 then
                return "No message selected."
            else
                set theMessage to item 1 of selectedMessages
                set theForward to forward theMessage opening window yes
                tell theForward
                    repeat with address in {recipients_list}
                        make new to recipient at end of to recipients with properties {{address:address}}
                    end repeat
                    repeat with address in {cc_list}
                        make new cc recipient at end of cc recipients with properties {{address:address}}
                    end repeat
                    {attachments_str}
                end tell
            end if
        end tell
        """
        try:
            run_applescript(script)
            return "Forwarded the selected email successfully."
        except subprocess.CalledProcessError:
            return "An email has to be viewed in Mail to forward it."

    def get_email_content(self) -> str:
        if not ensure_macos():
            return "This method is only supported on MacOS"

        script = f"""
        tell application "{self.mail_app}"
            activate
            set selectedMessages to selected messages of message viewer 1
            if (count of selectedMessages) < 1 then
                return "No message selected."
            else
                set theMessage to item 1 of selectedMessages
                set theContent to content of theMessage
                return theContent
            end if
        end tell
        """
        try:
            return run_applescript(script)
        except subprocess.CalledProcessError:
            return "No message selected or found."

    def find_and_select_first_email_from(self, sender: str) -> str:
        if not ensure_macos():
            return "This method is only supported on MacOS"

        script = f"""
        tell application "{self.mail_app}"
            set theSender to "{sender}"
            set theMessage to first message of inbox whose sender contains theSender
            set selected messages of message viewer 1 to {{theMessage}}
            activate
            open theMessage
        end tell
        """
        try:
            run_applescript(script)
            return "Found and selected the email successfully."
        except subprocess.CalledProcessError:
            return "No message found from the sender."

    @staticmethod
    def _format_email_addresses(emails: list[str]) -> str:
        return "{" + ", ".join([f'"{email}"' for email in emails]) + "}"

    @staticmethod
    def _format_attachments(attachments: list[str]) -> str:
        parts = []
        for att in attachments:
            att = att.replace('"', '\\"')
            parts.append(
                f'make new attachment with properties {{file name:"{att}"}} at after the last paragraph'
            )
        return "".join(parts)


@register_tool
class ComposeNewEmailTool(BaseTool):
    """Compose a new email with recipients, subject, context, and attachments.
    The recipients and cc parameters can be a single email or a list of emails.
    The attachments parameter can be a single file path or a list of file paths.
    The context parameter is optional and used to pass intermediate results.
    Put a map location in 'context' to send a location. Put a zoom link in 'context' to send it."""

    name: ClassVar[str] = "compose_new_email"

    def __init__(
        self,
        mail_service: Optional[object] = None,
        compose_email_agent: Optional[object] = None,
        contacts_service: Optional[object] = None,
        spotlight_service: Optional[object] = None,
    ) -> None:
        self._mail = mail_service or MacOSMailService()
        self._compose_agent = compose_email_agent
        self._contacts = contacts_service
        self._spotlight = spotlight_service

    async def _arun(
        self,
        recipients: list[str],
        cc: list[str],
        subject: str,
        context: str = "",
        attachments: list[str] | None = None,
    ) -> str:
        from src.tiny_agent.tiny_agent_tools import (
            ensure_email_formatting,
            ensure_file_paths,
        )
        from src.tiny_agent.models import ComposeEmailMode

        recipients = ensure_email_formatting(
            recipients if isinstance(recipients, list) else [recipients],
            self._contacts,
        )
        cc = ensure_email_formatting(
            cc if isinstance(cc, list) else [cc],
            self._contacts,
        )
        if isinstance(attachments, str):
            attachments = [attachments]
        if attachments and self._spotlight:
            attachments = ensure_file_paths(attachments, self._spotlight)
        elif not attachments:
            attachments = []

        body = context
        if self._compose_agent:
            body = await self._compose_agent(context=context, email_thread="", mode=ComposeEmailMode.NEW)

        return self._mail.compose_email(
            recipients=recipients, cc=cc, subject=subject, content=body, attachments=attachments,
        )


@register_tool
class ReplyToEmailTool(BaseTool):
    """Reply to the currently selected email in Mail.
    The cc parameter can be a single email or a list.
    The attachments parameter can be a single file path or a list.
    Context is optional, used to pass intermediate results."""

    name: ClassVar[str] = "reply_to_email"

    def __init__(
        self,
        mail_service: Optional[object] = None,
        compose_email_agent: Optional[object] = None,
        contacts_service: Optional[object] = None,
        spotlight_service: Optional[object] = None,
    ) -> None:
        self._mail = mail_service or MacOSMailService()
        self._compose_agent = compose_email_agent
        self._contacts = contacts_service
        self._spotlight = spotlight_service

    async def _arun(
        self,
        cc: list[str],
        context: str = "",
        attachments: list[str] | None = None,
    ) -> str:
        from src.tiny_agent.tiny_agent_tools import ensure_email_formatting, ensure_file_paths
        from src.tiny_agent.models import ComposeEmailMode

        cc = ensure_email_formatting(cc if isinstance(cc, list) else [cc], self._contacts)
        if isinstance(attachments, str):
            attachments = [attachments]
        if attachments and self._spotlight:
            attachments = ensure_file_paths(attachments, self._spotlight)
        elif not attachments:
            attachments = []

        email_thread = self._mail.get_email_content()
        if self._compose_agent:
            context = await self._compose_agent(
                context=context, email_thread=email_thread, mode=ComposeEmailMode.REPLY,
            )

        return self._mail.reply_to_email(cc=cc, content=context, attachments=attachments)


@register_tool
class ForwardEmailTool(BaseTool):
    """Forward the currently selected email in Mail.
    Recipients and cc can be single emails or lists.
    Attachments can be single paths or lists."""

    name: ClassVar[str] = "forward_email"

    def __init__(
        self,
        mail_service: Optional[object] = None,
        contacts_service: Optional[object] = None,
        spotlight_service: Optional[object] = None,
    ) -> None:
        self._mail = mail_service or MacOSMailService()
        self._contacts = contacts_service
        self._spotlight = spotlight_service

    async def _arun(
        self,
        recipients: list[str],
        cc: list[str],
        context: str = "",
        attachments: list[str] | None = None,
    ) -> str:
        from src.tiny_agent.tiny_agent_tools import ensure_email_formatting, ensure_file_paths

        recipients = ensure_email_formatting(
            recipients if isinstance(recipients, list) else [recipients], self._contacts,
        )
        cc = ensure_email_formatting(cc if isinstance(cc, list) else [cc], self._contacts)
        if isinstance(attachments, str):
            attachments = [attachments]
        if attachments and self._spotlight:
            attachments = ensure_file_paths(attachments, self._spotlight)
        elif not attachments:
            attachments = []

        return self._mail.forward_email(recipients=recipients, cc=cc, attachments=attachments)

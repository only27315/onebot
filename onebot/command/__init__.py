"""Slash command routing and built-in handlers."""

from onebot.command.builtin import register_builtin_commands
from onebot.command.router import CommandContext, CommandRouter

__all__ = ["CommandContext", "CommandRouter", "register_builtin_commands"]

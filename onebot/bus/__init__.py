"""Message bus module for decoupled channel-agent communication."""

from onebot.bus.events import InboundMessage, OutboundMessage
from onebot.bus.queue import MessageBus

__all__ = ["MessageBus", "InboundMessage", "OutboundMessage"]

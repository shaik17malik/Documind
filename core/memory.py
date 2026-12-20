from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class ChatMessage:
    role: str  # "user" or "assistant"
    content: str
    citations: List[Dict] = field(default_factory=list)
    latency_ms: Optional[float] = None


class ConversationMemory:
    """Manages multi-turn chat history and builds contextualized queries."""

    def __init__(self, max_turns: int = 6):
        self.max_turns = max_turns
        self.messages: List[ChatMessage] = []

    def add_user_message(self, content: str) -> None:
        self.messages.append(ChatMessage(role="user", content=content))

    def add_assistant_message(
        self,
        content: str,
        citations: Optional[List[Dict]] = None,
        latency_ms: Optional[float] = None,
    ) -> None:
        self.messages.append(
            ChatMessage(
                role="assistant",
                content=content,
                citations=citations or [],
                latency_ms=latency_ms,
            )
        )

    def get_recent_history_text(self) -> str:
        """Return recent conversation turns formatted for prompt context."""
        recent = self.messages[-(self.max_turns * 2) :]
        lines: List[str] = []
        for msg in recent:
            prefix = "User" if msg.role == "user" else "Assistant"
            lines.append(f"{prefix}: {msg.content}")
        return "\n".join(lines)

    def build_retrieval_query(self, current_question: str) -> str:
        """Combine the previous user question with the current follow-up if needed."""
        user_msgs = [m.content for m in self.messages if m.role == "user"]
        if len(user_msgs) >= 1 and len(current_question.split()) <= 10:
            # Include last user turn to help resolve pronouns like 'it', 'they', 'this policy'
            return f"{user_msgs[-1]} {current_question}"
        return current_question

    def clear(self) -> None:
        self.messages.clear()

import os
import logging
from datetime import datetime, timedelta
from typing import Optional
from app.models.task import TaskOut, TaskPriority


logger = logging.getLogger(__name__)


class PriorityAdvisor:
    """
    Advisor for suggesting task priorities.
    Strategy: Local heuristic by default, optional LLM call if OPEN_API_KEY exists.
    Fail-safe with timeout and mandatory fallback.
    """

    def __init__(
        self,
        llm_timeout: int = 3,
        use_llm: bool = True,
    ) -> None:
        """
        Initialize PriorityAdvisor.

        Args:
            llm_timeout: Timeout in seconds for LLM calls (default 3).
            use_llm: Whether to attempt LLM call if API key exists (default True).
        """
        self.llm_timeout = llm_timeout
        self.use_llm = use_llm
        self.api_key = os.getenv("OPEN_API_KEY", "").strip()

    def suggest_priority(self, task: TaskOut) -> TaskPriority:
        """
        Suggest a priority for a task.
        Tries LLM first (if enabled and key exists), falls back to local heuristic.
        """
        # Try LLM if enabled and key exists
        if self.use_llm and self.api_key:
            try:
                priority = self._suggest_priority_via_llm(task)
                if priority:
                    return priority
            except Exception as e:
                logger.warning(
                    f"LLM priority suggestion failed, falling back to heuristic: {e}"
                )

        # Fallback to local heuristic
        return self._suggest_priority_local(task)

    def _suggest_priority_local(self, task: TaskOut) -> TaskPriority:
        """
        Local heuristic for priority suggestion (no external calls).
        Considers due_date proximity, keywords, and description length.
        """
        urgency_score = 0

        # Check due_date proximity (high weight)
        if task.due_date:
            days_until_due = (task.due_date - datetime.now()).days

            if days_until_due <= 0:
                urgency_score += 50  # Overdue
            elif days_until_due == 1:
                urgency_score += 45  # Due tomorrow
            elif days_until_due <= 3:
                urgency_score += 35  # Due soon
            elif days_until_due <= 7:
                urgency_score += 20  # Due this week

        # Check title for urgency keywords
        urgent_keywords = [
            "urgent",
            "critical",
            "asap",
            "emergency",
            "blocker",
            "breaking",
        ]
        title_lower = task.title.lower()
        if any(kw in title_lower for kw in urgent_keywords):
            urgency_score += 30

        # Check description for urgency keywords
        if task.description:
            desc_lower = task.description.lower()
            if any(kw in desc_lower for kw in urgent_keywords):
                urgency_score += 15
            # Consider description length (longer = more detailed = might be important)
            if len(task.description) > 500:
                urgency_score += 5

        # Check assignee presence (assigned tasks might be more urgent)
        if task.assignee:
            urgency_score += 5

        # Map score to priority level
        if urgency_score >= 50:
            return TaskPriority.CRITICAL
        elif urgency_score >= 35:
            return TaskPriority.HIGH
        elif urgency_score >= 15:
            return TaskPriority.MEDIUM
        else:
            return TaskPriority.LOW

    def _suggest_priority_via_llm(self, task: TaskOut) -> Optional[TaskPriority]:
        """
        Call LLM API to suggest priority (optional, experimental).
        Requires OPEN_API_KEY environment variable.
        Returns None on timeout or error (triggers fallback to heuristic).
        """
        # Placeholder for LLM integration
        # To use OpenAI, uncomment the code below and install openai package:
        # pip install openai
        """
        try:
            import openai
            from openai import OpenAI

            client = OpenAI(api_key=self.api_key)

            prompt = f"""
You are a task prioritization expert. Analyze the following task and suggest a priority level.
Return ONLY one of: LOW, MEDIUM, HIGH, CRITICAL

Task:
Title: {task.title}
Description: {task.description or 'N/A'}
Due Date: {task.due_date or 'N/A'}
Assignee: {task.assignee or 'N/A'}
Current Status: {task.status}
"""

            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=10,
                timeout=self.llm_timeout,
            )

            suggested = response.choices[0].message.content.strip().upper()
            if suggested in ["LOW", "MEDIUM", "HIGH", "CRITICAL"]:
                logger.info(f"LLM suggested priority: {suggested}")
                return TaskPriority(suggested)

        except Exception as e:
            logger.warning(f"LLM call failed: {e}")
            return None
        """

        # Current implementation: no external LLM call (safe default)
        return None

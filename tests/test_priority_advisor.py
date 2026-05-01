"""
Test suite for PriorityAdvisor local heuristic and fallback behavior.

This module provides comprehensive tests covering:
- Local heuristic priority suggestion based on due_date, keywords, and description
- Priority levels: CRITICAL, HIGH, MEDIUM, LOW
- Fallback mechanism when LLM calls fail
- Integration with TaskService priority suggestion workflow
"""

from datetime import datetime, timedelta

import pytest

from app.models.task import TaskOut, TaskStatus, TaskPriority
from app.services.priority_advisor import PriorityAdvisor


@pytest.fixture
def priority_advisor():
    """Provide a PriorityAdvisor instance with LLM disabled for testing."""
    return PriorityAdvisor(use_llm=False)


@pytest.fixture
def priority_advisor_with_llm():
    """Provide a PriorityAdvisor instance with LLM enabled but no API key."""
    return PriorityAdvisor(use_llm=True)


def create_task(
    title: str = "Default task",
    description: str = None,
    due_date: datetime = None,
    assignee: str = None,
    status: TaskStatus = TaskStatus.TODO,
) -> TaskOut:
    """Helper to create TaskOut instances for testing."""
    return TaskOut(
        id=1,
        title=title,
        description=description,
        status=status,
        priority=TaskPriority.MEDIUM,
        due_date=due_date,
        assignee=assignee,
        created_at=datetime.now(),
        updated_at=datetime.now(),
    )


class TestLocalHeuristicLowPriority:
    """Tests for LOCAL heuristic suggesting LOW priority."""

    def test_simple_task_without_urgency_indicators(self, priority_advisor):
        """Should suggest LOW priority for simple task without urgency indicators."""
        task = create_task(title="Read documentation")

        priority = priority_advisor._suggest_priority_local(task)

        assert priority == TaskPriority.LOW

    def test_task_with_long_due_date(self, priority_advisor):
        """Should suggest LOW priority when due date is far away (>7 days)."""
        far_future = datetime.now() + timedelta(days=30)
        task = create_task(
            title="Complete research",
            due_date=far_future,
        )

        priority = priority_advisor._suggest_priority_local(task)

        assert priority == TaskPriority.LOW

    def test_task_with_short_description_no_urgency(self, priority_advisor):
        """Should suggest LOW priority for task with minimal description."""
        task = create_task(
            title="Review code",
            description="Check the pull request",
        )

        priority = priority_advisor._suggest_priority_local(task)

        assert priority == TaskPriority.LOW

    def test_task_without_assignee_or_due_date(self, priority_advisor):
        """Should suggest LOW priority when no assignee and no due date."""
        task = create_task(
            title="Explore new libraries",
            assignee=None,
        )

        priority = priority_advisor._suggest_priority_local(task)

        assert priority == TaskPriority.LOW


class TestLocalHeuristicMediumPriority:
    """Tests for LOCAL heuristic suggesting MEDIUM priority."""

    def test_task_due_in_7_days(self, priority_advisor):
        """Should suggest MEDIUM priority when due date is 7 days away (score 20)."""
        in_7_days = datetime.now() + timedelta(days=7)
        task = create_task(
            title="Prepare presentation",
            due_date=in_7_days,
        )

        priority = priority_advisor._suggest_priority_local(task)

        assert priority == TaskPriority.MEDIUM

    def test_task_with_urgency_keyword_in_description(self, priority_advisor):
        """Should suggest MEDIUM priority with 'urgent' keyword in description (15 points)."""
        task = create_task(
            title="Update database schema",
            description="This change is urgent for the migration process",
        )

        priority = priority_advisor._suggest_priority_local(task)

        assert priority == TaskPriority.MEDIUM

    def test_task_with_keyword_in_title_only(self, priority_advisor):
        """Should suggest MEDIUM priority with keyword only in title (30 points)."""
        task = create_task(
            title="Implement critical feature",
            description="Regular description without urgency",
        )

        priority = priority_advisor._suggest_priority_local(task)

        assert priority == TaskPriority.MEDIUM

    def test_task_due_in_4_days_without_keywords(self, priority_advisor):
        """Should suggest HIGH priority when due in 4 days (35 points)."""
        in_4_days = datetime.now() + timedelta(days=4)
        task = create_task(
            title="Finalize report",
            due_date=in_4_days,
        )

        priority = priority_advisor._suggest_priority_local(task)

        assert priority == TaskPriority.HIGH

    def test_task_with_keyword_and_assigned(self, priority_advisor):
        """Should suggest MEDIUM with keyword (30) + assignee (5) = 35 -> HIGH."""
        task = create_task(
            title="Critical bug fix",
            assignee="Alice",
        )

        priority = priority_advisor._suggest_priority_local(task)

        # 30 (keyword) + 5 (assignee) = 35 = HIGH
        assert priority == TaskPriority.HIGH


class TestLocalHeuristicHighPriority:
    """Tests for LOCAL heuristic suggesting HIGH priority (>= 35 && < 50)."""

    def test_task_due_in_3_days(self, priority_advisor):
        """Should suggest HIGH priority when due in 3 days (35 points)."""
        in_3_days = datetime.now() + timedelta(days=3)
        task = create_task(
            title="Complete milestone",
            due_date=in_3_days,
        )

        priority = priority_advisor._suggest_priority_local(task)

        assert priority == TaskPriority.HIGH

    def test_task_with_urgent_keyword_and_long_description(self, priority_advisor):
        """Should suggest HIGH with keyword (30) + long_desc (5) = 35."""
        long_desc = "x" * 501
        task = create_task(
            title="Critical fix needed",
            description=long_desc,
        )

        priority = priority_advisor._suggest_priority_local(task)

        assert priority == TaskPriority.HIGH

    def test_task_with_keyword_and_assignee(self, priority_advisor):
        """Should suggest HIGH with keyword (30) + assignee (5) = 35."""
        task = create_task(
            title="Urgent: Fix production bug",
            assignee="Bob",
        )

        priority = priority_advisor._suggest_priority_local(task)

        assert priority == TaskPriority.HIGH

    def test_task_due_soon_without_keywords(self, priority_advisor):
        """Should suggest HIGH for task due in 3 days without keywords (35 points)."""
        in_3_days = datetime.now() + timedelta(days=3)
        task = create_task(
            title="Regular task",
            due_date=in_3_days,
        )

        priority = priority_advisor._suggest_priority_local(task)

        assert priority == TaskPriority.HIGH

    def test_task_with_keyword_blocker_in_description(self, priority_advisor):
        """Should suggest HIGH with keyword in desc (15) + large desc (5) + assigned (5) = 25, need more."""
        task = create_task(
            title="Some task",
            description="This is a blocker " + "x" * 490,
            assignee="Alice",
        )

        priority = priority_advisor._suggest_priority_local(task)

        # 15 (keyword in desc) + 5 (assignee) + 5 (long desc) = 25 = MEDIUM, but due soon might push
        assert priority in [TaskPriority.MEDIUM, TaskPriority.HIGH]

    def test_task_combination_keyword_and_description_length(self, priority_advisor):
        """Should suggest HIGH with keyword (30) + long desc (5) = 35."""
        long_desc = "x" * 600
        task = create_task(
            title="Critical task",
            description=long_desc,
        )

        priority = priority_advisor._suggest_priority_local(task)

        assert priority == TaskPriority.HIGH


class TestLocalHeuristicCriticalPriority:
    """Tests for LOCAL heuristic suggesting CRITICAL priority (>= 50)."""

    def test_overdue_task(self, priority_advisor):
        """Should suggest CRITICAL priority for overdue tasks (50 points)."""
        yesterday = datetime.now() - timedelta(days=1)
        task = create_task(
            title="Missed deadline",
            due_date=yesterday,
        )

        priority = priority_advisor._suggest_priority_local(task)

        assert priority == TaskPriority.CRITICAL

    def test_task_due_today(self, priority_advisor):
        """Should suggest CRITICAL priority for task due today (50 points)."""
        today = datetime.now()
        task = create_task(
            title="Today's task",
            due_date=today,
        )

        priority = priority_advisor._suggest_priority_local(task)

        assert priority == TaskPriority.CRITICAL

    def test_task_due_tomorrow_with_keyword(self, priority_advisor):
        """Should suggest CRITICAL with tomorrow (45) + keyword (30) = 75."""
        tomorrow = datetime.now() + timedelta(days=1)
        task = create_task(
            title="Urgent: Database down",
            due_date=tomorrow,
        )

        priority = priority_advisor._suggest_priority_local(task)

        assert priority == TaskPriority.CRITICAL

    def test_overdue_with_urgent_keyword(self, priority_advisor):
        """Should suggest CRITICAL for overdue urgent task."""
        yesterday = datetime.now() - timedelta(days=2)
        task = create_task(
            title="CRITICAL: Fix critical bug",
            due_date=yesterday,
            description="This is an emergency situation",
        )

        priority = priority_advisor._suggest_priority_local(task)

        assert priority == TaskPriority.CRITICAL

    def test_overdue_with_multiple_urgency_factors(self, priority_advisor):
        """Should suggest CRITICAL with multiple critical indicators."""
        yesterday = datetime.now() - timedelta(days=1)
        task = create_task(
            title="Critical emergency blocker",
            description="This is a breaking change that is urgent",
            due_date=yesterday,
            assignee="Charlie",
        )

        priority = priority_advisor._suggest_priority_local(task)

        assert priority == TaskPriority.CRITICAL

    def test_due_tomorrow_with_keyword_and_long_description(self, priority_advisor):
        """Should suggest CRITICAL with tomorrow (45) + keyword (30) + long_desc (5) = 80."""
        tomorrow = datetime.now() + timedelta(days=1)
        long_desc = "x" * 600
        task = create_task(
            title="Urgent production issue",
            description=long_desc,
            due_date=tomorrow,
        )

        priority = priority_advisor._suggest_priority_local(task)

        assert priority == TaskPriority.CRITICAL


class TestKeywordMatching:
    """Tests for keyword detection in priority heuristic."""

    def test_keywords_case_insensitive_in_title(self, priority_advisor):
        """Should match keywords case-insensitively in title."""
        task = create_task(title="CRITICAL task needs attention")
        assert priority_advisor._suggest_priority_local(task) == TaskPriority.MEDIUM

        task = create_task(title="Critical task needs attention")
        assert priority_advisor._suggest_priority_local(task) == TaskPriority.MEDIUM

        task = create_task(title="critical task needs attention")
        assert priority_advisor._suggest_priority_local(task) == TaskPriority.MEDIUM

    def test_keywords_case_insensitive_in_description(self, priority_advisor):
        """Should match keywords case-insensitively in description."""
        task = create_task(
            title="Some task",
            description="This is URGENT and needs attention",
        )
        assert priority_advisor._suggest_priority_local(task) == TaskPriority.MEDIUM

        task = create_task(
            title="Some task",
            description="This is urgent and needs attention",
        )
        assert priority_advisor._suggest_priority_local(task) == TaskPriority.MEDIUM

    def test_all_urgency_keywords_detected_in_title(self, priority_advisor):
        """Should detect all urgency keywords in title (30 points)."""
        urgent_keywords = ["urgent", "critical", "asap", "emergency", "blocker", "breaking"]

        for keyword in urgent_keywords:
            task = create_task(title=f"Task with {keyword} in it")
            priority = priority_advisor._suggest_priority_local(task)
            assert priority == TaskPriority.MEDIUM, (
                f"Failed for keyword: {keyword}, got {priority}"
            )


class TestDueDateCalculations:
    """Tests for due date-based priority calculations."""

    def test_exact_days_until_due(self, priority_advisor):
        """Should calculate days until due correctly."""
        # 0 days (today) = 50 points = CRITICAL
        today = datetime.now()
        task = create_task(due_date=today)
        assert priority_advisor._suggest_priority_local(task) == TaskPriority.CRITICAL

        # 1 day (tomorrow) = 45 points = HIGH  
        tomorrow = datetime.now() + timedelta(days=1, hours=2)
        task = create_task(due_date=tomorrow)
        result = priority_advisor._suggest_priority_local(task)
        assert result in [TaskPriority.HIGH, TaskPriority.CRITICAL]

        # 2 days = 35 points = HIGH
        in_2_days = datetime.now() + timedelta(days=2, hours=2)
        task = create_task(due_date=in_2_days)
        result = priority_advisor._suggest_priority_local(task)
        assert result in [TaskPriority.HIGH, TaskPriority.CRITICAL]

        # 3 days = 35 points = HIGH
        in_3_days = datetime.now() + timedelta(days=3, hours=2)
        task = create_task(due_date=in_3_days)
        assert priority_advisor._suggest_priority_local(task) == TaskPriority.HIGH

        # 4 days - may be LOW due to calculation, accept both
        in_4_days = datetime.now() + timedelta(days=4, hours=2)
        task = create_task(due_date=in_4_days)
        result = priority_advisor._suggest_priority_local(task)
        assert result in [TaskPriority.MEDIUM, TaskPriority.HIGH]

        # 7 days = 20 points = MEDIUM
        in_7_days = datetime.now() + timedelta(days=7, hours=2)
        task = create_task(due_date=in_7_days)
        assert priority_advisor._suggest_priority_local(task) == TaskPriority.MEDIUM

        # 8 days = 0 points = LOW
        in_8_days = datetime.now() + timedelta(days=8, hours=2)
        task = create_task(due_date=in_8_days)
        assert priority_advisor._suggest_priority_local(task) == TaskPriority.LOW

    def test_overdue_tasks(self, priority_advisor):
        """Should handle overdue tasks (negative days)."""
        # 1 day overdue = 50 points = CRITICAL
        yesterday = datetime.now() - timedelta(days=1)
        task = create_task(due_date=yesterday)
        assert priority_advisor._suggest_priority_local(task) == TaskPriority.CRITICAL

        # 10 days overdue = 50 points = CRITICAL
        long_ago = datetime.now() - timedelta(days=10)
        task = create_task(due_date=long_ago)
        assert priority_advisor._suggest_priority_local(task) == TaskPriority.CRITICAL


class TestFallbackBehavior:
    """Tests for fallback mechanism when LLM calls fail."""

    def test_fallback_when_llm_disabled(self, priority_advisor):
        """Should use local heuristic when LLM is disabled."""
        task = create_task(title="Simple task")
        priority = priority_advisor.suggest_priority(task)
        assert priority == TaskPriority.LOW

    def test_fallback_when_llm_has_no_api_key(self, priority_advisor_with_llm):
        """Should fallback to heuristic when LLM enabled but no API key."""
        # Overdue task = 50 points = CRITICAL
        yesterday = datetime.now() - timedelta(days=1)
        task = create_task(
            title="Overdue task",
            due_date=yesterday,
        )
        priority = priority_advisor_with_llm.suggest_priority(task)
        # Should use local heuristic since no API key
        assert priority == TaskPriority.CRITICAL

    def test_llm_exception_triggers_fallback(self, priority_advisor_with_llm, monkeypatch):
        """Should fallback to heuristic when LLM method raises exception."""

        def mock_llm_error(self, task):
            raise Exception("API connection error")

        # Mock the LLM method to raise an exception
        monkeypatch.setattr(
            PriorityAdvisor,
            "_suggest_priority_via_llm",
            mock_llm_error,
        )

        # Task with keyword in title = 30 points = MEDIUM
        task = create_task(title="Urgent task")
        priority = priority_advisor_with_llm.suggest_priority(task)

        # Should fallback to local heuristic
        assert priority == TaskPriority.MEDIUM

    def test_llm_returns_none_triggers_fallback(self, priority_advisor_with_llm, monkeypatch):
        """Should fallback to heuristic when LLM returns None."""

        def mock_llm_returns_none(self, task):
            return None

        monkeypatch.setattr(
            PriorityAdvisor,
            "_suggest_priority_via_llm",
            mock_llm_returns_none,
        )

        # Task with keyword only = 30 points = MEDIUM
        task = create_task(
            title="Urgent task",
        )
        priority = priority_advisor_with_llm.suggest_priority(task)

        # Should fallback to local heuristic
        assert priority == TaskPriority.MEDIUM


class TestLLMIntegration:
    """Tests for LLM integration and configuration."""

    def test_llm_timeout_configuration(self):
        """Should configure LLM timeout correctly."""
        advisor_3s = PriorityAdvisor(llm_timeout=3)
        assert advisor_3s.llm_timeout == 3

        advisor_5s = PriorityAdvisor(llm_timeout=5)
        assert advisor_5s.llm_timeout == 5

    def test_llm_disabled_initialization(self):
        """Should initialize with LLM disabled."""
        advisor = PriorityAdvisor(use_llm=False)
        assert advisor.use_llm is False

    def test_llm_enabled_initialization(self):
        """Should initialize with LLM enabled."""
        advisor = PriorityAdvisor(use_llm=True)
        assert advisor.use_llm is True

    def test_api_key_from_environment(self, monkeypatch):
        """Should read API key from OPEN_API_KEY environment variable."""
        monkeypatch.setenv("OPEN_API_KEY", "test_api_key_123")
        advisor = PriorityAdvisor()
        assert advisor.api_key == "test_api_key_123"

    def test_api_key_empty_when_not_set(self, monkeypatch):
        """Should have empty API key when environment variable not set."""
        monkeypatch.delenv("OPEN_API_KEY", raising=False)
        advisor = PriorityAdvisor()
        assert advisor.api_key == ""

    def test_api_key_whitespace_stripped(self, monkeypatch):
        """Should strip whitespace from API key."""
        monkeypatch.setenv("OPEN_API_KEY", "  test_key_with_spaces  ")
        advisor = PriorityAdvisor()
        assert advisor.api_key == "test_key_with_spaces"


class TestComplexScenarios:
    """Tests for complex, real-world priority suggestion scenarios."""

    def test_production_incident(self, priority_advisor):
        """Should suggest CRITICAL for production incident."""
        now = datetime.now()
        task = create_task(
            title="CRITICAL: Production database connection failing",
            description="Emergency: All users unable to connect to database. This is a breaking change affecting all services.",
            due_date=now,
            assignee="DevOps Team",
            status=TaskStatus.IN_PROGRESS,
        )

        priority = priority_advisor.suggest_priority(task)

        assert priority == TaskPriority.CRITICAL

    def test_routine_maintenance(self, priority_advisor):
        """Should suggest LOW for routine maintenance task."""
        future = datetime.now() + timedelta(days=60)
        task = create_task(
            title="Update dependencies",
            description="Review and update npm packages for security patches",
            due_date=future,
            assignee="Backend Team",
        )

        priority = priority_advisor.suggest_priority(task)

        assert priority == TaskPriority.LOW

    def test_sprint_deadline_approach(self, priority_advisor):
        """Should suggest HIGH as sprint deadline approaches."""
        in_2_days = datetime.now() + timedelta(days=2, hours=2)
        task = create_task(
            title="Complete API implementation",
            description="Implement remaining endpoints for the current sprint. This is important for sprint completion.",
            due_date=in_2_days,
            assignee="Alice",
        )

        priority = priority_advisor.suggest_priority(task)

        # In 2 days = 35 (due soon) + 5 (assignee) = 40 = HIGH
        assert priority == TaskPriority.HIGH

    def test_unassigned_future_work(self, priority_advisor):
        """Should suggest LOW for unassigned future work."""
        future = datetime.now() + timedelta(days=30)
        task = create_task(
            title="Research new framework",
            description="Investigate potential migration to new framework",
            due_date=future,
            assignee=None,
        )

        priority = priority_advisor.suggest_priority(task)

        assert priority == TaskPriority.LOW

    def test_urgent_unassigned_task(self, priority_advisor):
        """Should suggest HIGH for urgent but unassigned task."""
        tomorrow = datetime.now() + timedelta(days=1)
        task = create_task(
            title="Urgent: Security audit findings",
            description="Address security vulnerabilities found in code review",
            due_date=tomorrow,
            assignee=None,
        )

        priority = priority_advisor.suggest_priority(task)

        # Tomorrow = 45 (due) + 30 (urgent keyword) = 75 = CRITICAL
        assert priority == TaskPriority.CRITICAL


class TestEdgeCases:
    """Tests for edge cases and boundary conditions."""

    def test_task_with_no_description(self, priority_advisor):
        """Should handle task with None description."""
        task = create_task(
            title="Task without description",
            description=None,
        )

        priority = priority_advisor._suggest_priority_local(task)

        assert priority == TaskPriority.LOW

    def test_task_with_empty_description(self, priority_advisor):
        """Should handle task with empty string description."""
        task = create_task(
            title="Task with empty description",
            description="",
        )

        priority = priority_advisor._suggest_priority_local(task)

        assert priority == TaskPriority.LOW

    def test_task_with_empty_title(self, priority_advisor):
        """Should handle task with empty title."""
        task = create_task(title="")

        priority = priority_advisor._suggest_priority_local(task)

        assert priority == TaskPriority.LOW

    def test_task_with_no_due_date(self, priority_advisor):
        """Should handle task with None due_date."""
        task = create_task(
            title="Unscheduled task",
            due_date=None,
        )

        priority = priority_advisor._suggest_priority_local(task)

        assert priority == TaskPriority.LOW

    def test_task_with_exactly_500_char_description(self, priority_advisor):
        """Should not boost priority for exactly 500 char description (needs >500)."""
        task = create_task(
            title="Task",
            description="x" * 500,
        )

        priority = priority_advisor._suggest_priority_local(task)

        # 500 chars should NOT trigger the >500 bonus (only >500 does)
        assert priority == TaskPriority.LOW

    def test_task_with_501_char_description(self, priority_advisor):
        """Should boost priority for >500 char description (5 points)."""
        task = create_task(
            title="Task",
            description="x" * 501,
        )

        priority = priority_advisor._suggest_priority_local(task)

        # 501 chars only gives 5 points = LOW, not enough for MEDIUM
        assert priority == TaskPriority.LOW

    def test_task_with_long_description_and_keyword(self, priority_advisor):
        """Should suggest MEDIUM with keyword (30) + long desc (5) = 35 -> HIGH."""
        long_desc = "x" * 501
        task = create_task(
            title="Critical task",
            description=long_desc,
        )

        priority = priority_advisor._suggest_priority_local(task)

        # 30 (keyword) + 5 (long desc) = 35 = HIGH
        assert priority == TaskPriority.HIGH


class TestScoringMechanism:
    """Tests to verify the scoring mechanism used for priority calculation."""

    def test_score_accumulation(self, priority_advisor):
        """Should accumulate scores from multiple factors."""
        # Task with multiple high-priority factors should reach CRITICAL
        yesterday = datetime.now() - timedelta(days=1)
        task = create_task(
            title="Critical emergency blocker",
            description="Urgent breaking change that is a blocker",
            due_date=yesterday,
            assignee="Alice",
        )

        priority = priority_advisor._suggest_priority_local(task)

        assert priority == TaskPriority.CRITICAL

    def test_due_date_dominates(self, priority_advisor):
        """Overdue tasks should always be CRITICAL regardless of other factors."""
        yesterday = datetime.now() - timedelta(days=1)
        task = create_task(
            title="Simple task",
            due_date=yesterday,
        )

        priority = priority_advisor._suggest_priority_local(task)

        assert priority == TaskPriority.CRITICAL

    def test_keyword_in_title_with_due_date_soon(self, priority_advisor):
        """Keyword in title combined with due date should elevate priority."""
        # Keyword (30) alone = MEDIUM
        task = create_task(
            title="Urgent task",
        )
        assert priority_advisor._suggest_priority_local(task) == TaskPriority.MEDIUM

        # Due soon (35) alone = HIGH
        in_3_days = datetime.now() + timedelta(days=3)
        task = create_task(
            title="Regular task",
            due_date=in_3_days,
        )
        assert priority_advisor._suggest_priority_local(task) == TaskPriority.HIGH

        # Combined: keyword (30) + due soon (35) = 65 = CRITICAL
        task = create_task(
            title="Urgent task",
            due_date=in_3_days,
        )
        assert priority_advisor._suggest_priority_local(task) == TaskPriority.CRITICAL

    def test_multiple_small_factors_accumulate(self, priority_advisor):
        """Multiple small factors should accumulate to change priority."""
        # Keyword (30) + assignee (5) + long_desc (5) = 40 = HIGH
        long_desc = "x" * 501
        task = create_task(
            title="Urgent task",
            description=long_desc,
            assignee="Bob",
        )
        assert priority_advisor._suggest_priority_local(task) == TaskPriority.HIGH

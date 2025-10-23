"""
Enterprise Forensic System - Task Management
Autonomous task generation, scheduling, and execution
"""

import asyncio
from typing import Dict, List, Any, Optional, Set, Callable
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from enum import Enum
import uuid

from ..utils.logging_config import get_logger
from ..utils.metrics import get_metrics_collector


logger = get_logger(__name__)
metrics = get_metrics_collector()


class TaskStatus(str, Enum):
    """Task execution status"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class TaskPriority(str, Enum):
    """Task priority levels"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


@dataclass
class Task:
    """Task definition"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    description: str = ""
    category: str = "general"
    priority: TaskPriority = TaskPriority.MEDIUM
    status: TaskStatus = TaskStatus.PENDING
    dependencies: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert task to dictionary"""
        data = asdict(self)
        data['created_at'] = self.created_at.isoformat()
        data['started_at'] = self.started_at.isoformat() if self.started_at else None
        data['completed_at'] = self.completed_at.isoformat() if self.completed_at else None
        return data


class AutonomousTaskManager:
    """
    Autonomous task management system

    Features:
    - Self-generating task lists based on analysis results
    - Dependency management
    - Priority-based scheduling
    - Concurrent task execution
    - Progress tracking and metrics
    """

    def __init__(self, max_concurrent_tasks: int = 10, max_cycles: int = 1000):
        """
        Initialize task manager

        Args:
            max_concurrent_tasks: Maximum number of tasks to run concurrently
            max_cycles: Maximum number of analysis cycles
        """
        self.tasks: Dict[str, Task] = {}
        self.completed_task_ids: Set[str] = set()
        self.failed_task_ids: Set[str] = set()
        self.current_cycle = 0
        self.max_concurrent_tasks = max_concurrent_tasks
        self.max_cycles = max_cycles
        self.task_handlers: Dict[str, Callable] = {}
        self.analysis_results: Dict[str, Any] = {}

        logger.info(
            "Initialized autonomous task manager",
            max_concurrent=max_concurrent_tasks,
            max_cycles=max_cycles
        )

    def register_task_handler(self, category: str, handler: Callable) -> None:
        """
        Register a handler function for a task category

        Args:
            category: Task category name
            handler: Async function to handle tasks of this category
        """
        self.task_handlers[category] = handler
        logger.debug(f"Registered handler for category: {category}")

    def add_task(
        self,
        description: str,
        category: str,
        priority: TaskPriority = TaskPriority.MEDIUM,
        dependencies: Optional[List[str]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Task:
        """
        Add a new task

        Args:
            description: Task description
            category: Task category
            priority: Task priority
            dependencies: List of task IDs that must complete first
            metadata: Additional task metadata

        Returns:
            Created task
        """
        task = Task(
            description=description,
            category=category,
            priority=priority,
            dependencies=dependencies or [],
            metadata=metadata or {}
        )

        self.tasks[task.id] = task
        logger.info(
            "Added new task",
            task_id=task.id,
            description=description,
            category=category,
            priority=priority
        )

        # Update metrics
        self._update_task_metrics()

        return task

    def get_task(self, task_id: str) -> Optional[Task]:
        """Get task by ID"""
        return self.tasks.get(task_id)

    def get_pending_tasks(self) -> List[Task]:
        """Get all pending tasks"""
        return [
            task for task in self.tasks.values()
            if task.status == TaskStatus.PENDING
        ]

    def get_runnable_tasks(self) -> List[Task]:
        """Get tasks that are ready to run (all dependencies satisfied)"""
        runnable = []

        for task in self.get_pending_tasks():
            # Check if all dependencies are completed
            if all(dep_id in self.completed_task_ids for dep_id in task.dependencies):
                runnable.append(task)

        # Sort by priority
        priority_order = {
            TaskPriority.CRITICAL: 0,
            TaskPriority.HIGH: 1,
            TaskPriority.MEDIUM: 2,
            TaskPriority.LOW: 3
        }
        runnable.sort(key=lambda t: priority_order[t.priority])

        return runnable

    async def execute_task(self, task: Task) -> Dict[str, Any]:
        """
        Execute a single task

        Args:
            task: Task to execute

        Returns:
            Task execution result
        """
        # Mark task as running
        task.status = TaskStatus.RUNNING
        task.started_at = datetime.now(timezone.utc)

        logger.info(
            "Executing task",
            task_id=task.id,
            description=task.description,
            category=task.category
        )

        try:
            # Get handler for task category
            handler = self.task_handlers.get(task.category)

            if not handler:
                raise ValueError(f"No handler registered for category: {task.category}")

            # Execute task handler
            result = await handler(task)

            # Mark task as completed
            task.status = TaskStatus.COMPLETED
            task.completed_at = datetime.now(timezone.utc)
            task.result = result

            self.completed_task_ids.add(task.id)

            duration = (task.completed_at - task.started_at).total_seconds()

            logger.info(
                "Task completed successfully",
                task_id=task.id,
                duration=duration
            )

            # Record metrics
            metrics.record_task_execution(
                task_type=task.category,
                status="completed",
                duration=duration
            )

            return result

        except Exception as e:
            # Mark task as failed
            task.status = TaskStatus.FAILED
            task.completed_at = datetime.now(timezone.utc)
            task.error = str(e)

            self.failed_task_ids.add(task.id)

            duration = (task.completed_at - task.started_at).total_seconds()

            logger.error(
                "Task failed",
                task_id=task.id,
                error=str(e),
                duration=duration
            )

            # Record metrics
            metrics.record_task_execution(
                task_type=task.category,
                status="failed",
                duration=duration
            )
            metrics.record_error(
                error_type=type(e).__name__,
                component="task_manager"
            )

            raise

        finally:
            self._update_task_metrics()

    async def execute_tasks_concurrently(self, tasks: List[Task]) -> List[Dict[str, Any]]:
        """
        Execute multiple tasks concurrently

        Args:
            tasks: List of tasks to execute

        Returns:
            List of task results
        """
        # Limit concurrent execution
        semaphore = asyncio.Semaphore(self.max_concurrent_tasks)

        async def execute_with_semaphore(task: Task):
            async with semaphore:
                return await self.execute_task(task)

        # Execute tasks concurrently
        results = await asyncio.gather(
            *[execute_with_semaphore(task) for task in tasks],
            return_exceptions=True
        )

        return results

    def generate_initial_tasks(self) -> List[Task]:
        """Generate initial task list for investigation"""
        initial_tasks = [
            {
                "description": "Consolidate and validate Python codebase",
                "category": "code_consolidation",
                "priority": TaskPriority.CRITICAL,
                "dependencies": []
            },
            {
                "description": "Validate all API credentials and connections",
                "category": "api_validation",
                "priority": TaskPriority.CRITICAL,
                "dependencies": []
            },
            {
                "description": "Mine local data sources for seed data",
                "category": "data_mining",
                "priority": TaskPriority.HIGH,
                "dependencies": []
            },
            {
                "description": "Search USPTO for relevant patents",
                "category": "patent_search",
                "priority": TaskPriority.CRITICAL,
                "dependencies": ["api_validation"]
            },
            {
                "description": "Search USPTO for relevant trademarks",
                "category": "trademark_search",
                "priority": TaskPriority.HIGH,
                "dependencies": ["api_validation"]
            },
            {
                "description": "Analyze blockchain addresses and transactions",
                "category": "blockchain_analysis",
                "priority": TaskPriority.CRITICAL,
                "dependencies": ["api_validation", "data_mining"]
            },
            {
                "description": "Build entity relationship graphs",
                "category": "graph_construction",
                "priority": TaskPriority.HIGH,
                "dependencies": ["patent_search", "trademark_search", "blockchain_analysis"]
            },
            {
                "description": "Perform temporal analysis (1985-present)",
                "category": "temporal_analysis",
                "priority": TaskPriority.CRITICAL,
                "dependencies": ["graph_construction"]
            },
            {
                "description": "Detect fraud patterns and anomalies",
                "category": "pattern_detection",
                "priority": TaskPriority.HIGH,
                "dependencies": ["temporal_analysis"]
            },
            {
                "description": "Generate evidence summary and insights",
                "category": "evidence_generation",
                "priority": TaskPriority.CRITICAL,
                "dependencies": ["pattern_detection"]
            }
        ]

        tasks = []
        for task_def in initial_tasks:
            task = self.add_task(**task_def)
            tasks.append(task)

        logger.info(f"Generated {len(tasks)} initial tasks")

        return tasks

    def generate_followup_tasks(self, cycle_results: Dict[str, Any]) -> List[Task]:
        """
        Generate follow-up tasks based on analysis results

        Args:
            cycle_results: Results from previous analysis cycle

        Returns:
            List of new tasks
        """
        new_tasks = []

        # Analyze results to determine what additional investigation is needed
        # This is where the "autonomous" aspect comes in

        # Example: If we found patents, dig deeper into assignments
        if cycle_results.get("patents_found", 0) > 0:
            task = self.add_task(
                description=f"Deep analysis of {cycle_results['patents_found']} patents found",
                category="patent_deep_analysis",
                priority=TaskPriority.HIGH,
                metadata={"cycle": self.current_cycle}
            )
            new_tasks.append(task)

        # Example: If we found suspicious transactions, trace them
        if cycle_results.get("suspicious_transactions", 0) > 0:
            task = self.add_task(
                description="Trace suspicious transaction flows",
                category="transaction_tracing",
                priority=TaskPriority.CRITICAL,
                metadata={"cycle": self.current_cycle}
            )
            new_tasks.append(task)

        # Example: If we found new entities, research them
        if cycle_results.get("new_entities", 0) > 0:
            task = self.add_task(
                description="Research newly discovered entities",
                category="entity_research",
                priority=TaskPriority.HIGH,
                metadata={"cycle": self.current_cycle}
            )
            new_tasks.append(task)

        logger.info(
            f"Generated {len(new_tasks)} follow-up tasks for cycle {self.current_cycle}",
            cycle=self.current_cycle
        )

        return new_tasks

    async def run_analysis_cycle(self) -> Dict[str, Any]:
        """
        Execute one complete analysis cycle

        Returns:
            Cycle execution results
        """
        logger.info(f"Starting analysis cycle {self.current_cycle}")

        # Get runnable tasks
        runnable_tasks = self.get_runnable_tasks()

        if not runnable_tasks:
            logger.warning("No runnable tasks available")
            return {
                "cycle": self.current_cycle,
                "tasks_executed": 0,
                "tasks_completed": 0,
                "tasks_failed": 0
            }

        logger.info(f"Executing {len(runnable_tasks)} tasks")

        # Execute tasks
        results = await self.execute_tasks_concurrently(runnable_tasks)

        # Count successes and failures
        completed = sum(1 for r in results if not isinstance(r, Exception))
        failed = len(results) - completed

        cycle_results = {
            "cycle": self.current_cycle,
            "tasks_executed": len(runnable_tasks),
            "tasks_completed": completed,
            "tasks_failed": failed,
            "results": [r for r in results if not isinstance(r, Exception)]
        }

        # Store results
        self.analysis_results[f"cycle_{self.current_cycle}"] = cycle_results

        logger.info(
            f"Completed analysis cycle {self.current_cycle}",
            executed=len(runnable_tasks),
            completed=completed,
            failed=failed
        )

        return cycle_results

    def _update_task_metrics(self) -> None:
        """Update task-related metrics"""
        pending_count = sum(1 for t in self.tasks.values() if t.status == TaskStatus.PENDING)
        running_count = sum(1 for t in self.tasks.values() if t.status == TaskStatus.RUNNING)

        metrics.update_pending_tasks(pending_count)
        metrics.update_active_tasks(running_count)

    def get_statistics(self) -> Dict[str, Any]:
        """Get task execution statistics"""
        return {
            "total_tasks": len(self.tasks),
            "completed": len(self.completed_task_ids),
            "failed": len(self.failed_task_ids),
            "pending": sum(1 for t in self.tasks.values() if t.status == TaskStatus.PENDING),
            "running": sum(1 for t in self.tasks.values() if t.status == TaskStatus.RUNNING),
            "current_cycle": self.current_cycle,
            "completion_rate": len(self.completed_task_ids) / len(self.tasks) if self.tasks else 0
        }

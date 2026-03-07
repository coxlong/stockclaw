# backtest-runner Specification

## Purpose
TBD - created by archiving change add-web-dashboard. Update Purpose after archive.
## Requirements
### Requirement: Asynchronous Task Execution
The system SHALL execute backtests asynchronously to avoid blocking API requests.

#### Scenario: Submit backtest task
- **WHEN** client submits a backtest request
- **THEN** the system creates a task, queues it for execution, and returns immediately with task_id

### Requirement: Task Queue Management
The system SHALL maintain an in-memory queue for backtest tasks.

#### Scenario: Queue multiple tasks
- **WHEN** multiple backtest requests are submitted
- **THEN** the system queues them and executes sequentially or concurrently based on configuration

### Requirement: Task Status Tracking
The system SHALL track and report the status of each backtest task.

#### Scenario: Query task status
- **WHEN** client queries task status by task_id
- **THEN** the system returns one of: pending, running, completed, failed

### Requirement: Progress Reporting
The system SHALL report backtest execution progress.

#### Scenario: Track progress
- **WHEN** a backtest is running
- **THEN** the system updates progress percentage and current operation (e.g., "Processing day 150/300")

### Requirement: Task Cancellation
The system SHALL allow cancellation of pending or running tasks.

#### Scenario: Cancel task
- **WHEN** client sends cancel request for a task
- **THEN** the system marks the task as cancelled and stops execution if running

### Requirement: Task Result Storage
The system SHALL store backtest results temporarily for retrieval.

#### Scenario: Retrieve results
- **WHEN** client requests results for a completed task
- **THEN** the system returns the full backtest results including metrics, trades, and state history

### Requirement: Task Cleanup
The system SHALL clean up old task results to prevent memory leaks.

#### Scenario: Automatic cleanup
- **WHEN** a task result is older than configured retention period (default 24 hours)
- **THEN** the system removes the task data from memory

### Requirement: Concurrent Execution Limit
The system SHALL limit the number of concurrent backtest executions.

#### Scenario: Max concurrency reached
- **WHEN** the number of running backtests reaches the limit (default 2)
- **THEN** new tasks remain in pending state until a slot becomes available

### Requirement: Error Handling
The system SHALL handle backtest execution errors gracefully.

#### Scenario: Backtest fails
- **WHEN** an error occurs during backtest execution
- **THEN** the system marks the task as failed, stores error message, and releases the execution slot


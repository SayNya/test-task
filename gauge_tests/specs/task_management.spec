# Task Management API Tests

This specification tests the task management API functionality including CRUD operations.

## Task Creation and Retrieval

* Start the test environment
* Create a task with name "Test Task" and description "Test Description"
* Verify the task was created successfully
* Retrieve the created task by ID
* Verify the retrieved task has correct details

## Task List and Pagination

* Start the test environment
* Create multiple tasks for pagination testing
* Get the first page of tasks with page size 2
* Verify pagination information is correct
* Get the second page of tasks
* Verify the second page contains remaining tasks

## Task Status Management

* Start the test environment
* Create a task with status "created"
* Update the task status to "in_progress"
* Verify the task status was updated correctly
* Update the task status to "completed"
* Verify the task is now completed

## Task Search and Filtering

* Start the test environment
* Create tasks with different names and descriptions
* Search for tasks containing "important"
* Verify only matching tasks are returned
* Filter tasks by status "created"
* Verify only created tasks are returned

## Task Update Operations

* Start the test environment
* Create a task with initial data
* Update the task name to "Updated Task Name"
* Verify the task name was updated
* Update the task description to "Updated Description"
* Verify the task description was updated
* Verify other fields remained unchanged

## Task Deletion

* Start the test environment
* Create a task for deletion testing
* Delete the created task
* Verify the task was deleted successfully
* Try to retrieve the deleted task
* Verify the task is not found

## Error Handling

* Start the test environment
* Try to retrieve a non-existent task
* Verify a 404 error is returned
* Try to create a task with invalid data
* Verify validation errors are returned
* Try to update a non-existent task
* Verify appropriate error response

## Task Statistics

* Start the test environment
* Create tasks with different statuses
* Get task statistics
* Verify statistics show correct counts for each status
* Verify total count is accurate

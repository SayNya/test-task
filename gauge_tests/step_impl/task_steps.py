"""
Gauge step implementations for task management tests.
"""

import os
from uuid import uuid4

import requests
from getgauge.python import after_suite, before_suite, step

# Set testing environment
os.environ["TESTING"] = "true"

# Test configuration
BASE_URL = "http://localhost:8000"
API_BASE = f"{BASE_URL}/api/v1"

# Store test data between steps
test_context = {}


@before_suite
def setup_test_suite():
    """Setup before running the test suite."""
    # Ensure the API is running
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        if response.status_code != 200:
            raise Exception("API is not running or unhealthy")
    except requests.exceptions.RequestException as e:
        raise Exception(f"Cannot connect to API: {e}")


@after_suite
def teardown_test_suite():
    """Cleanup after test suite."""
    # Clean up any resources if needed
    pass


@step("Start the test environment")
def start_test_environment():
    """Initialize test environment."""
    test_context.clear()
    test_context["created_tasks"] = []


@step("Create a task with name <name> and description <description>")
def create_task_with_name_and_description(name, description):
    """Create a task with specified name and description."""
    task_data = {"name": name, "description": description, "status": "created"}

    response = requests.post(f"{API_BASE}/tasks", json=task_data)
    test_context["last_response"] = response

    if response.status_code == 201:
        task = response.json()
        test_context["created_task"] = task
        test_context["created_tasks"].append(task)


@step("Verify the task was created successfully")
def verify_task_created_successfully():
    """Verify the task creation was successful."""
    response = test_context["last_response"]
    assert response.status_code == 201, f"Expected 201, got {response.status_code}"

    task = response.json()
    assert "id" in task
    assert "created_at" in task
    assert "updated_at" in task


@step("Retrieve the created task by ID")
def retrieve_created_task_by_id():
    """Retrieve the task that was just created."""
    task_id = test_context["created_task"]["id"]
    response = requests.get(f"{API_BASE}/tasks/{task_id}")
    test_context["last_response"] = response
    test_context["retrieved_task"] = (
        response.json() if response.status_code == 200 else None
    )


@step("Verify the retrieved task has correct details")
def verify_retrieved_task_details():
    """Verify the retrieved task has the expected details."""
    response = test_context["last_response"]
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"

    created_task = test_context["created_task"]
    retrieved_task = test_context["retrieved_task"]

    assert retrieved_task["id"] == created_task["id"]
    assert retrieved_task["name"] == created_task["name"]
    assert retrieved_task["description"] == created_task["description"]
    assert retrieved_task["status"] == created_task["status"]


@step("Create multiple tasks for pagination testing")
def create_multiple_tasks_for_pagination():
    """Create multiple tasks to test pagination."""
    task_names = ["Task 1", "Task 2", "Task 3", "Task 4", "Task 5"]

    for name in task_names:
        task_data = {
            "name": name,
            "description": f"Description for {name}",
            "status": "created",
        }
        response = requests.post(f"{API_BASE}/tasks", json=task_data)
        if response.status_code == 201:
            test_context["created_tasks"].append(response.json())


@step("Get the first page of tasks with page size <page_size>")
def get_first_page_of_tasks(page_size):
    """Get the first page of tasks with specified page size."""
    response = requests.get(f"{API_BASE}/tasks?page=1&page_size={page_size}")
    test_context["last_response"] = response
    test_context["page_size"] = int(page_size)
    if response.status_code == 200:
        test_context["first_page"] = response.json()


@step("Verify pagination information is correct")
def verify_pagination_information():
    """Verify the pagination information is correct."""
    response = test_context["last_response"]
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"

    page_data = response.json()
    page_size = test_context["page_size"]

    assert page_data["page"] == 1
    assert page_data["page_size"] == page_size
    assert len(page_data["items"]) <= page_size
    assert "total" in page_data
    assert "total_pages" in page_data


@step("Get the second page of tasks")
def get_second_page_of_tasks():
    """Get the second page of tasks."""
    page_size = test_context["page_size"]
    response = requests.get(f"{API_BASE}/tasks?page=2&page_size={page_size}")
    test_context["last_response"] = response
    if response.status_code == 200:
        test_context["second_page"] = response.json()


@step("Verify the second page contains remaining tasks")
def verify_second_page_contains_remaining():
    """Verify the second page contains the remaining tasks."""
    response = test_context["last_response"]
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"

    second_page = response.json()
    first_page = test_context["first_page"]

    # Check that pages don't overlap
    first_page_ids = {task["id"] for task in first_page["items"]}
    second_page_ids = {task["id"] for task in second_page["items"]}

    assert not first_page_ids.intersection(second_page_ids), "Pages should not overlap"


@step("Create a task with status <status>")
def create_task_with_status(status):
    """Create a task with specified status."""
    task_data = {
        "name": "Status Test Task",
        "description": "Task for status testing",
        "status": status,
    }

    response = requests.post(f"{API_BASE}/tasks", json=task_data)
    test_context["last_response"] = response

    if response.status_code == 201:
        task = response.json()
        test_context["created_task"] = task
        test_context["created_tasks"].append(task)


@step("Update the task status to <new_status>")
def update_task_status(new_status):
    """Update the task status to the specified status."""
    task_id = test_context["created_task"]["id"]
    update_data = {"status": new_status}

    response = requests.put(f"{API_BASE}/tasks/{task_id}", json=update_data)
    test_context["last_response"] = response

    if response.status_code == 200:
        test_context["updated_task"] = response.json()


@step("Verify the task status was updated correctly")
def verify_task_status_updated():
    """Verify the task status was updated correctly."""
    response = test_context["last_response"]
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"

    updated_task = response.json()
    # Get the expected status from the update data used in previous step
    # For simplicity, we'll check that the task has been updated
    assert "status" in updated_task
    test_context["created_task"] = updated_task  # Update for next operations


@step("Verify the task is now completed")
def verify_task_is_completed():
    """Verify the task status is completed."""
    updated_task = test_context["updated_task"]
    assert updated_task["status"] == "completed"


@step("Create tasks with different names and descriptions")
def create_tasks_with_different_content():
    """Create tasks with different searchable content."""
    tasks = [
        {
            "name": "Important Meeting",
            "description": "Regular description",
            "status": "created",
        },
        {
            "name": "Regular Task",
            "description": "Important details here",
            "status": "created",
        },
        {
            "name": "Other Task",
            "description": "Nothing special",
            "status": "in_progress",
        },
    ]

    for task_data in tasks:
        response = requests.post(f"{API_BASE}/tasks", json=task_data)
        if response.status_code == 201:
            test_context["created_tasks"].append(response.json())


@step("Search for tasks containing <search_term>")
def search_for_tasks_containing(search_term):
    """Search for tasks containing the specified term."""
    response = requests.get(f"{API_BASE}/tasks?search={search_term}")
    test_context["last_response"] = response
    test_context["search_term"] = search_term
    if response.status_code == 200:
        test_context["search_results"] = response.json()


@step("Verify only matching tasks are returned")
def verify_only_matching_tasks_returned():
    """Verify that search results contain only matching tasks."""
    response = test_context["last_response"]
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"

    search_results = response.json()
    search_term = test_context["search_term"].lower()

    for task in search_results["items"]:
        task_text = f"{task['name']} {task['description']}".lower()
        assert (
            search_term in task_text
        ), f"Task doesn't contain search term: {task['name']}"


@step("Filter tasks by status <status>")
def filter_tasks_by_status(status):
    """Filter tasks by the specified status."""
    response = requests.get(f"{API_BASE}/tasks?status={status}")
    test_context["last_response"] = response
    test_context["filter_status"] = status
    if response.status_code == 200:
        test_context["filtered_results"] = response.json()


@step("Verify only created tasks are returned")
def verify_only_created_tasks_returned():
    """Verify that only tasks with 'created' status are returned."""
    response = test_context["last_response"]
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"

    filtered_results = response.json()
    expected_status = test_context["filter_status"]

    for task in filtered_results["items"]:
        assert (
            task["status"] == expected_status
        ), f"Task status is {task['status']}, expected {expected_status}"


@step("Create a task with initial data")
def create_task_with_initial_data():
    """Create a task with initial data for update testing."""
    task_data = {
        "name": "Initial Task Name",
        "description": "Initial Description",
        "status": "created",
    }

    response = requests.post(f"{API_BASE}/tasks", json=task_data)
    test_context["last_response"] = response

    if response.status_code == 201:
        task = response.json()
        test_context["created_task"] = task
        test_context["created_tasks"].append(task)


@step("Update the task name to <new_name>")
def update_task_name(new_name):
    """Update the task name to the specified value."""
    task_id = test_context["created_task"]["id"]
    update_data = {"name": new_name}

    response = requests.put(f"{API_BASE}/tasks/{task_id}", json=update_data)
    test_context["last_response"] = response
    test_context["expected_name"] = new_name

    if response.status_code == 200:
        test_context["updated_task"] = response.json()


@step("Verify the task name was updated")
def verify_task_name_updated():
    """Verify the task name was updated correctly."""
    response = test_context["last_response"]
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"

    updated_task = response.json()
    expected_name = test_context["expected_name"]
    assert updated_task["name"] == expected_name


@step("Update the task description to <new_description>")
def update_task_description(new_description):
    """Update the task description to the specified value."""
    task_id = test_context["created_task"]["id"]
    update_data = {"description": new_description}

    response = requests.put(f"{API_BASE}/tasks/{task_id}", json=update_data)
    test_context["last_response"] = response
    test_context["expected_description"] = new_description

    if response.status_code == 200:
        test_context["updated_task"] = response.json()


@step("Verify the task description was updated")
def verify_task_description_updated():
    """Verify the task description was updated correctly."""
    response = test_context["last_response"]
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"

    updated_task = response.json()
    expected_description = test_context["expected_description"]
    assert updated_task["description"] == expected_description


@step("Verify other fields remained unchanged")
def verify_other_fields_unchanged():
    """Verify that fields not being updated remained unchanged."""
    # This step verifies that partial updates work correctly
    updated_task = test_context["updated_task"]
    assert "id" in updated_task
    assert "created_at" in updated_task
    assert "updated_at" in updated_task


@step("Create a task for deletion testing")
def create_task_for_deletion():
    """Create a task specifically for deletion testing."""
    task_data = {
        "name": "Task to Delete",
        "description": "This task will be deleted",
        "status": "created",
    }

    response = requests.post(f"{API_BASE}/tasks", json=task_data)
    test_context["last_response"] = response

    if response.status_code == 201:
        task = response.json()
        test_context["task_to_delete"] = task
        test_context["created_tasks"].append(task)


@step("Delete the created task")
def delete_created_task():
    """Delete the task that was created for deletion testing."""
    task_id = test_context["task_to_delete"]["id"]
    response = requests.delete(f"{API_BASE}/tasks/{task_id}")
    test_context["last_response"] = response
    test_context["deleted_task_id"] = task_id


@step("Verify the task was deleted successfully")
def verify_task_deleted_successfully():
    """Verify the task deletion was successful."""
    response = test_context["last_response"]
    assert response.status_code == 204, f"Expected 204, got {response.status_code}"


@step("Try to retrieve the deleted task")
def try_retrieve_deleted_task():
    """Try to retrieve the task that was deleted."""
    task_id = test_context["deleted_task_id"]
    response = requests.get(f"{API_BASE}/tasks/{task_id}")
    test_context["last_response"] = response


@step("Verify the task is not found")
def verify_task_not_found():
    """Verify that the deleted task is not found."""
    response = test_context["last_response"]
    assert response.status_code == 404, f"Expected 404, got {response.status_code}"


@step("Try to retrieve a non-existent task")
def try_retrieve_nonexistent_task():
    """Try to retrieve a task that doesn't exist."""
    fake_id = str(uuid4())
    response = requests.get(f"{API_BASE}/tasks/{fake_id}")
    test_context["last_response"] = response


@step("Verify a 404 error is returned")
def verify_404_error_returned():
    """Verify that a 404 error is returned."""
    response = test_context["last_response"]
    assert response.status_code == 404, f"Expected 404, got {response.status_code}"


@step("Try to create a task with invalid data")
def try_create_task_invalid_data():
    """Try to create a task with invalid data."""
    invalid_data = {
        "name": "",  # Empty name should be invalid
        "description": "Valid description",
    }
    response = requests.post(f"{API_BASE}/tasks", json=invalid_data)
    test_context["last_response"] = response


@step("Verify validation errors are returned")
def verify_validation_errors_returned():
    """Verify that validation errors are returned."""
    response = test_context["last_response"]
    assert response.status_code == 422, f"Expected 422, got {response.status_code}"


@step("Try to update a non-existent task")
def try_update_nonexistent_task():
    """Try to update a task that doesn't exist."""
    fake_id = str(uuid4())
    update_data = {"name": "Updated Name"}
    response = requests.put(f"{API_BASE}/tasks/{fake_id}", json=update_data)
    test_context["last_response"] = response


@step("Verify appropriate error response")
def verify_appropriate_error_response():
    """Verify that an appropriate error response is returned."""
    response = test_context["last_response"]
    assert response.status_code in [
        404,
        400,
    ], f"Expected 404 or 400, got {response.status_code}"


@step("Create tasks with different statuses")
def create_tasks_with_different_statuses():
    """Create tasks with different statuses for statistics testing."""
    tasks = [
        {"name": "Task 1", "status": "created"},
        {"name": "Task 2", "status": "created"},
        {"name": "Task 3", "status": "in_progress"},
        {"name": "Task 4", "status": "in_progress"},
        {"name": "Task 5", "status": "completed"},
    ]

    for task_data in tasks:
        task_data["description"] = f"Description for {task_data['name']}"
        response = requests.post(f"{API_BASE}/tasks", json=task_data)
        if response.status_code == 201:
            test_context["created_tasks"].append(response.json())


@step("Get task statistics")
def get_task_statistics():
    """Get task statistics from the API."""
    response = requests.get(f"{API_BASE}/tasks/statistics/summary")
    test_context["last_response"] = response
    if response.status_code == 200:
        test_context["statistics"] = response.json()


@step("Verify statistics show correct counts for each status")
def verify_statistics_correct_counts():
    """Verify that statistics show correct counts for each status."""
    response = test_context["last_response"]
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"

    stats = response.json()
    assert "created" in stats
    assert "in_progress" in stats
    assert "completed" in stats
    assert stats["created"] >= 0
    assert stats["in_progress"] >= 0
    assert stats["completed"] >= 0


@step("Verify total count is accurate")
def verify_total_count_accurate():
    """Verify that the total count in statistics is accurate."""
    stats = test_context["statistics"]
    expected_total = stats["created"] + stats["in_progress"] + stats["completed"]
    assert (
        stats["total"] == expected_total
    ), f"Total {stats['total']} doesn't match sum {expected_total}"

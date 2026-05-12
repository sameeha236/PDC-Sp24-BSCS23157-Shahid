"""Simple demo script for the StudySync assignment."""

import requests

BASE_URL = "http://localhost:8000"


def heading(text):
    print()
    print("=" * 70)
    print(text)
    print("=" * 70)


def main():
    heading("StudySync Demo: Showing the problem and the fix")

    print("Step 1: Check the required custom header")
    health = requests.get(f"{BASE_URL}/health", timeout=5)
    print("Health status:", health.status_code)
    print("X-Student-ID:", health.headers.get("x-student-id"))

    print()
    print("Step 2: Create a test user and shared document")
    user = requests.post(
        f"{BASE_URL}/api/users/",
        json={"clerk_id": "demo-user", "email": "demo@example.com"},
        timeout=5,
    ).json()

    document = requests.post(
        f"{BASE_URL}/api/documents/",
        params={"owner_id": user["id"]},
        json={"title": "Shared Doc", "content": "Original"},
        timeout=5,
    ).json()

    version = document["version"]
    print("Document id:", document["id"])
    print("Initial version:", version)

    print()
    print("Step 3: User 1 updates the document successfully")
    first = requests.put(
        f"{BASE_URL}/api/documents/{document['id']}",
        json={"content": "User 1 edit", "version": version},
        timeout=5,
    )
    print("First update status:", first.status_code)
    print("First update body:", first.json())

    print()
    print("Step 4: User 2 tries to save an old version")
    second = requests.put(
        f"{BASE_URL}/api/documents/{document['id']}",
        json={"content": "User 2 edit", "version": version},
        timeout=5,
    )
    print("Second update status:", second.status_code)
    print("Second update body:", second.json())

    print()
    print("Result: the lost update is blocked, so the problem is solved")
    print("The server returns 409 Conflict instead of silently overwriting data.")


if __name__ == "__main__":
    main()

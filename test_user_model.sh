#!/bin/bash

# Test script for Task 1.3 - User Model & Schema
# Make sure the server is running before executing this script

BASE_URL="http://localhost:8000"
echo "🧪 Testing User Model & Schema (Task 1.3)"
echo "========================================"
echo ""

# Test 1: Create a test user
echo "1️⃣  Creating a test user..."
curl -X POST "${BASE_URL}/test/users/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email": "john@example.com",
    "oauth_provider": "google",
    "oauth_id": "google_12345"
  }'
echo -e "\n"

# Test 2: Create another user
echo "2️⃣  Creating another test user..."
curl -X POST "${BASE_URL}/test/users/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Jane Smith",
    "email": "jane@example.com",
    "oauth_provider": "google",
    "oauth_id": "google_67890"
  }'
echo -e "\n"

# Test 3: Get all users
echo "3️⃣  Fetching all users..."
curl -X GET "${BASE_URL}/test/users/"
echo -e "\n"

# Test 4: Get user by ID
echo "4️⃣  Fetching user with ID 1..."
curl -X GET "${BASE_URL}/test/users/1"
echo -e "\n"

# Test 5: Update user role
echo "5️⃣  Updating user 1 role to 'leaser'..."
curl -X PATCH "${BASE_URL}/test/users/1/role?role=leaser" \
  -H "Content-Type: application/json"
echo -e "\n"

# Test 6: Update another user role
echo "6️⃣  Updating user 2 role to 'buyer'..."
curl -X PATCH "${BASE_URL}/test/users/2/role?role=buyer" \
  -H "Content-Type: application/json"
echo -e "\n"

# Test 7: Get all users again to see roles
echo "7️⃣  Fetching all users with updated roles..."
curl -X GET "${BASE_URL}/test/users/"
echo -e "\n"

echo ""
echo "✅ Test complete! Check the API docs at: ${BASE_URL}/docs"

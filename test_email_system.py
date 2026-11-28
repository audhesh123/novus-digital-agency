#!/usr/bin/env python3
"""
Test Suite for NovusDigital Dynamic Email Notification System
Validates all test requirements and edge cases against http://localhost:8081.
"""

import urllib.request
import urllib.parse
import json
import sys
import os

BASE_URL = "http://localhost:8081"
API_URL = f"{BASE_URL}/api/send-quote"

def run_test(name, payload, expected_status, check_fn=None):
    print(f"\n--- [TEST] {name} ---")
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        API_URL,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    try:
        with urllib.request.urlopen(req) as response:
            status = response.getcode()
            body = response.read().decode("utf-8")
            res_json = json.loads(body)
            assert status == expected_status, f"Expected {expected_status}, got {status}: {body}"
            if check_fn:
                check_fn(res_json)
            print(f"✅ PASSED (Status: {status})")
            return res_json
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8")
        try:
            res_json = json.loads(body)
        except Exception:
            res_json = {"raw": body}
        assert e.code == expected_status, f"Expected {expected_status}, got {e.code}: {body}"
        if check_fn:
            check_fn(res_json)
        print(f"✅ PASSED (Expected Status: {e.code})")
        return res_json

def main():
    print(f"Starting test suite against {API_URL}...")

    # Test 1: Full fields completed
    def check_full(res):
        assert res["success"] is True
        assert res["recipient"] == "audhesh123@gmail.com"
        assert res["client_name"] == "Sarah Connor"
        assert "ref_code" in res
        print(f"   Ref Code: {res['ref_code']}")
        print(f"   Message: {res['message']}")

    run_test(
        "Scenario 1: Form with ALL fields completed & special characters",
        {
            "full_name": "Sarah Connor",
            "email_address": "sarah.connor@cyberdyne.io",
            "company_name": "Cyberdyne Systems & Co. <Tech>",
            "phone_number": "+1 (555) 019-2834",
            "service_type": "ecommerce-development",
            "contact_method": "whatsapp",
            "budget_range": "2.5k-5k",
            "project_description": "We need a robust, high-availability e-commerce store with stripe & apple pay integration.\nTimeline: Urgent & critical!\nSpecial characters test: <script>alert(1)</script> & \"quotes\" and 'single'!",
            "website_url_trap": ""
        },
        200,
        check_full
    )

    # Test 2: Optional fields empty
    def check_optional(res):
        assert res["success"] is True
        assert res["client_name"] == "Alex Rivera"

    run_test(
        "Scenario 2: Optional fields empty (company, phone, contact method empty)",
        {
            "full_name": "Alex Rivera",
            "email_address": "alex.rivera@example.com",
            "company_name": "",
            "phone_number": "",
            "service_type": "website-development",
            "contact_method": "",
            "budget_range": "under-1k",
            "project_description": "Looking to build a personal portfolio website with a blog.",
            "website_url_trap": ""
        },
        200,
        check_optional
    )

    # Test 3: Invalid email rejected
    def check_invalid_email(res):
        assert res["success"] is False
        assert "errors" in res
        assert "email_address" in res["errors"]
        print(f"   Validation Error: {res['errors']['email_address']}")

    run_test(
        "Scenario 3: Invalid email address rejected",
        {
            "full_name": "John Doe",
            "email_address": "not-an-email-address",
            "service_type": "website-development",
            "project_description": "Valid description for testing invalid email."
        },
        400,
        check_invalid_email
    )

    # Test 4: Missing required fields
    def check_missing_name(res):
        assert res["success"] is False
        assert "errors" in res
        assert "full_name" in res["errors"]
        print(f"   Validation Error: {res['errors']['full_name']}")

    run_test(
        "Scenario 4: Missing required full name",
        {
            "full_name": "",
            "email_address": "john@example.com",
            "service_type": "website-development",
            "project_description": "Missing name test."
        },
        400,
        check_missing_name
    )

    # Test 5A: Email Header Injection attempt in email rejected by email validator
    def check_injection_email(res):
        assert res["success"] is False
        assert "email_address" in res["errors"]
        print(f"   Email injection properly blocked: {res['errors']['email_address']}")

    run_test(
        "Scenario 5A: Header Injection in email address rejected",
        {
            "full_name": "Test User",
            "email_address": "normal@domain.com\r\nCc: evil@bad.com",
            "service_type": "web-app-development",
            "project_description": "Testing injection prevention."
        },
        400,
        check_injection_email
    )

    # Test 5B: Header injection in text fields sanitized cleanly without CRLF
    def check_injection_name(res):
        assert res["success"] is True
        assert "\n" not in res["client_name"]
        assert "\r" not in res["client_name"]
        print(f"   Sanitized client name: {res['client_name']}")

    run_test(
        "Scenario 5B: Header injection in full_name sanitized",
        {
            "full_name": "Injected Name\r\nBcc: hacker@bad.com\r\nSubject: Pwned",
            "email_address": "legitimate.user@example.com",
            "service_type": "web-app-development",
            "project_description": "Testing that CRLF injection is stripped from name headers."
        },
        200,
        check_injection_name
    )

    # Test 6: Honeypot bot trap
    def check_honeypot(res):
        assert res["success"] is True
        print(f"   Bot silently intercepted: {res['message']}")

    run_test(
        "Scenario 6: Spam Honeypot Bot Trap",
        {
            "full_name": "Bot Spammer",
            "email_address": "spammer@botnet.ru",
            "service_type": "website-development",
            "project_description": "Buy cheap watches at badsite.com",
            "website_url_trap": "https://automated-spam-bot.com"
        },
        200,
        check_honeypot
    )

    print("\n============================================================")
    print("🎉 ALL 6 API TEST SCENARIOS PASSED SUCCESSFULLY!")
    print("============================================================\n")

if __name__ == "__main__":
    main()

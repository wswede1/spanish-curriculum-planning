"""Schoology API integration for syncing completion grades."""

import os
import time
import hmac
import hashlib
import secrets
from urllib.parse import quote
from typing import Dict, Any
import requests


class SchoologyService:
    """Service for syncing grades to Schoology via OAuth 1.0."""

    def __init__(
        self,
        consumer_key: str | None = None,
        consumer_secret: str | None = None,
        domain: str | None = None,
    ):
        """Initialize Schoology client.

        Args:
            consumer_key: Schoology API consumer key
            consumer_secret: Schoology API consumer secret
            domain: Schoology domain (e.g., 'school.schoology.com')
        """
        self.consumer_key = consumer_key or os.getenv("SCHOOLOGY_CONSUMER_KEY")
        self.consumer_secret = consumer_secret or os.getenv("SCHOOLOGY_CONSUMER_SECRET")
        self.domain = domain or os.getenv("SCHOOLOGY_DOMAIN", "api.schoology.com")

        if not self.consumer_key or not self.consumer_secret:
            raise ValueError("Schoology API credentials must be set")

        self.base_url = f"https://{self.domain}/v1"

    def _generate_oauth_signature(
        self, method: str, url: str, params: Dict[str, str]
    ) -> str:
        """Generate OAuth 1.0 signature.

        Args:
            method: HTTP method (GET, POST, etc.)
            url: Full API URL
            params: OAuth parameters

        Returns:
            Base64-encoded HMAC-SHA1 signature
        """
        # Sort parameters
        sorted_params = sorted(params.items())
        param_string = "&".join(
            f"{quote(str(k), safe='')}={quote(str(v), safe='')}"
            for k, v in sorted_params
        )

        # Create signature base string
        base_string = f"{method.upper()}&{quote(url, safe='')}&{quote(param_string, safe='')}"

        # Create signing key
        signing_key = f"{quote(self.consumer_secret, safe='')}&"

        # Generate signature
        signature = hmac.new(
            signing_key.encode(), base_string.encode(), hashlib.sha1
        ).digest()

        import base64

        return base64.b64encode(signature).decode()

    def _build_auth_header(self, method: str, url: str) -> str:
        """Build OAuth 1.0 Authorization header.

        Args:
            method: HTTP method
            url: Full API URL

        Returns:
            Authorization header value
        """
        oauth_params = {
            "oauth_consumer_key": self.consumer_key,
            "oauth_signature_method": "HMAC-SHA1",
            "oauth_timestamp": str(int(time.time())),
            "oauth_nonce": secrets.token_hex(16),
            "oauth_version": "1.0",
        }

        # Generate signature
        signature = self._generate_oauth_signature(method, url, oauth_params)
        oauth_params["oauth_signature"] = signature

        # Build header
        header_parts = [f'{k}="{quote(str(v), safe="")}"' for k, v in oauth_params.items()]
        return "OAuth " + ", ".join(header_parts)

    def submit_grade(
        self,
        section_id: str,
        assignment_id: str,
        student_id: str,
        grade: int,
    ) -> Dict[str, Any]:
        """Submit a completion grade to Schoology.

        Args:
            section_id: Schoology section ID
            assignment_id: Schoology assignment ID
            student_id: Schoology student ID
            grade: Grade value (100 for complete, 50 for incomplete)

        Returns:
            Response dict with success status
        """
        url = f"{self.base_url}/sections/{section_id}/assignments/{assignment_id}/grades/{student_id}"

        headers = {
            "Authorization": self._build_auth_header("PUT", url),
            "Content-Type": "application/json",
        }

        data = {"grade": grade, "comment": "Auto-graded completion"}

        try:
            response = requests.put(url, headers=headers, json=data, timeout=10)
            response.raise_for_status()
            return {"success": True, "grade": grade, "student_id": student_id}
        except requests.RequestException as e:
            return {
                "success": False,
                "error": str(e),
                "student_id": student_id,
            }

    def batch_submit_grades(
        self, section_id: str, assignment_id: str, grades: list[Dict[str, Any]]
    ) -> list[Dict[str, Any]]:
        """Submit multiple completion grades.

        Args:
            section_id: Schoology section ID
            assignment_id: Schoology assignment ID
            grades: List of dicts with keys: student_id, grade

        Returns:
            List of response dicts
        """
        results = []
        for grade_data in grades:
            result = self.submit_grade(
                section_id=section_id,
                assignment_id=assignment_id,
                student_id=grade_data["student_id"],
                grade=grade_data["grade"],
            )
            results.append(result)
            time.sleep(0.5)  # Rate limiting
        return results

    def create_assignment(
        self,
        section_id: str,
        title: str,
        description: str,
        max_points: int = 100,
        due_date: str | None = None,
    ) -> Dict[str, Any]:
        """Create a new assignment in Schoology.

        Args:
            section_id: Schoology section ID
            title: Assignment title
            description: Assignment description
            max_points: Maximum points (default 100)
            due_date: Due date in YYYY-MM-DD format

        Returns:
            Dict with assignment details including assignment_id
        """
        url = f"{self.base_url}/sections/{section_id}/assignments"

        headers = {
            "Authorization": self._build_auth_header("POST", url),
            "Content-Type": "application/json",
        }

        data = {
            "title": title,
            "description": description,
            "max_points": max_points,
            "grading_scale": max_points,
            "grading_type": "numeric",
        }

        if due_date:
            data["due"] = due_date

        try:
            response = requests.post(url, headers=headers, json=data, timeout=10)
            response.raise_for_status()
            return {"success": True, "assignment": response.json()}
        except requests.RequestException as e:
            return {"success": False, "error": str(e)}

    def get_section_students(self, section_id: str) -> list[Dict[str, Any]]:
        """Get list of students enrolled in a section.

        Args:
            section_id: Schoology section ID

        Returns:
            List of student dicts with id, name, email
        """
        url = f"{self.base_url}/sections/{section_id}/enrollments"

        headers = {
            "Authorization": self._build_auth_header("GET", url),
            "Accept": "application/json",
        }

        try:
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            enrollments = response.json().get("enrollment", [])

            students = []
            for enrollment in enrollments:
                if enrollment.get("admin") == "0":  # Not an admin/teacher
                    students.append(
                        {
                            "student_id": enrollment.get("uid"),
                            "name": enrollment.get("name_display"),
                            "email": enrollment.get("primary_email"),
                        }
                    )
            return students
        except requests.RequestException as e:
            print(f"Error fetching students: {e}")
            return []

import base64
import json
import unittest
from email import message_from_bytes, policy
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch
from urllib.parse import parse_qs

from fastapi.testclient import TestClient

from src.enquiries import app


class EnquiryTests(unittest.TestCase):
    def setUp(self):
        self.env = SimpleNamespace(
            ENQUIRIES=SimpleNamespace(limit=AsyncMock(return_value={"success": True})),
            TURNSTILE_SECRET="test-secret",
            GMAIL_SENDER="contact@example.org",
            GOOGLE_CLIENT_ID="client",
            GOOGLE_CLIENT_SECRET="secret",
            GOOGLE_REFRESH_TOKEN="refresh",
        )

        async def worker(scope, receive, send):
            scope["env"] = self.env
            await app(scope, receive, send)

        self.client = TestClient(
            worker, headers={"Origin": "http://testserver", "CF-Connecting-IP": "192.0.2.1"}
        )
        self.booking = {"Name": "Sam", "Email": "sam@example.org", "Event": "Summer fête", "Venue": "Park"}

        self.booking["cf-turnstile-response"] = "visitor-token"
        self.verified = {"success": True, "hostname": "testserver", "action": "band"}

    @patch("src.enquiries.post_for_json")
    def test_booking_goes_to_the_band_with_the_visitor_as_reply_to(self, post):
        post.side_effect = [self.verified, {"access_token": "access"}, {"id": "sent"}]
        response = self.client.post(
            "/api/band",
            json={**self.booking, "To": "other@example.org", "Date": "2028-02-29", "Details": "Two\nlines"},
        )
        self.assertEqual(response.status_code, 204)
        verify, token, send = post.await_args_list
        self.assertEqual(parse_qs(verify.args[2])["response"], ["visitor-token"])
        self.assertEqual(parse_qs(token.args[2])["refresh_token"], ["refresh"])
        self.assertEqual(send.args[1]["Authorization"], "Bearer access")
        raw = base64.urlsafe_b64decode(json.loads(send.args[2])["raw"])
        message = message_from_bytes(raw, policy=policy.default)
        self.assertEqual(message["From"], "contact@example.org")
        self.assertEqual(message["To"], "glostergladiatorsscoutband@gmail.com")
        self.assertEqual(message["Reply-To"], "sam@example.org")
        self.assertIn("Summer fête", message.get_content())
        self.assertIn("2028-02-29", message.get_content())
        self.assertIn("Two\r\nlines", message.get_content())

    @patch("src.enquiries.post_for_json")
    def test_rejects_invalid_or_excessive_enquiries_before_verification(self, post):
        for fields in [
            {"cf-turnstile-response": ""},
            {"Name": " "},
            {"Email": "a@b.co\nBcc: x@example.org"},
            {"Date": "2027-02-29"},
        ]:
            with self.subTest(fields=fields):
                self.assertEqual(self.client.post("/api/band", json=self.booking | fields).status_code, 400)
        self.assertEqual(self.client.post("/api/band", json={"Details": "x" * 17000}).status_code, 413)
        response = self.client.post(
            "/api/band", json=self.booking, headers={"Origin": "https://other.example"}
        )
        self.assertEqual(response.status_code, 403)
        self.env.ENQUIRIES.limit.return_value = {"success": False}
        self.assertEqual(self.client.post("/api/band", json=self.booking).status_code, 429)
        post.assert_not_awaited()

    @patch("src.enquiries.post_for_json")
    def test_rejects_failed_or_unrelated_challenges_before_contacting_google(self, post):
        for result in [{"success": False}, {"hostname": "other.example"}, {"action": "contact"}]:
            with self.subTest(result=result):
                post.side_effect = [self.verified | result]
                self.assertEqual(self.client.post("/api/band", json=self.booking).status_code, 403)

    @patch("src.enquiries.post_for_json")
    def test_requires_gmail_to_accept_the_message(self, post):
        post.side_effect = [self.verified, {"access_token": "access"}, {}]
        self.assertEqual(self.client.post("/api/band", json=self.booking).status_code, 503)

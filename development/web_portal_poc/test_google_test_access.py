import hashlib
import json
import unittest
from datetime import datetime, timezone
from unittest.mock import Mock, patch

import deploy_classroom_portal as deploy


class GoogleTestAccessTest(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 11, 30, tzinfo=timezone.utc)
        self.semester = int(datetime(2027, 3, 1, 19, tzinfo=timezone.utc).timestamp())
        self.deadline = int(datetime(2027, 1, 30, 19, tzinfo=timezone.utc).timestamp())
        self.account = '123456789012'
        self.arn = f'arn:aws:secretsmanager:us-east-1:{self.account}:secret:jdu/web-portal/test-class/google-test-Ab1234'
        self.config = dict(client_id='-'.join(('123', 'test.apps.googleusercontent.com')),
                           client_secret='-'.join(('GOCSPX', 'synthetic-test-client-secret')),
                           email='allowed.test@gmail.com', lab_id='lab-'+'a'*20,
                           expires_at=self.deadline)
        self.sm = Mock()
        self.sm.describe_secret.return_value = dict(ARN=self.arn)

    def access(self):
        self.sm.get_secret_value.return_value = dict(SecretString=json.dumps(self.config))
        with patch.object(deploy, 'datetime') as clock:
            clock.now.return_value = self.now
            return deploy.google_test_access(self.sm, self.account, self.arn,
                                             str(self.semester), '-'.join(('999', 'school.apps.googleusercontent.com')))

    def test_two_month_access_keeps_single_email_lab_and_exact_deadline(self):
        arn, access = self.access()
        digest = hashlib.sha256(self.config['email'].encode('ascii')).hexdigest()
        self.assertEqual(arn, self.arn)
        self.assertEqual(access, f"{self.config['lab_id']}:{digest}:{self.deadline}")
        self.sm.put_secret_value.assert_not_called()

    def test_deadline_must_be_future_integer_and_within_semester(self):
        for deadline in (int(self.now.timestamp()), int(self.now.timestamp())-1,
                         self.semester+1, True, str(self.deadline)):
            with self.subTest(deadline=deadline):
                self.config['expires_at'] = deadline
                with self.assertRaises(ValueError):
                    self.access()
        self.config['expires_at'] = self.semester
        self.assertTrue(self.access()[1].endswith(':'+str(self.semester)))

    def test_disabled_does_not_read_credentials(self):
        self.assertEqual(deploy.google_test_access(self.sm, self.account, 'disabled',
                                                  str(self.semester), 'school'), ('disabled', ''))
        self.sm.describe_secret.assert_not_called()
        self.sm.get_secret_value.assert_not_called()

    def test_other_account_secret_is_rejected_before_reading(self):
        self.sm.describe_secret.return_value = dict(ARN=self.arn.replace(self.account, '999999999999'))
        with self.assertRaises(ValueError):
            self.access()
        self.sm.get_secret_value.assert_not_called()

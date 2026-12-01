"""One teacher run must finish activation before claiming the classroom is ready."""
import contextlib
import io
from types import SimpleNamespace
import unittest
from unittest.mock import Mock,patch

import classroom_portal_setup as setup


class MissingSecret(Exception):
    pass


class ClassroomPortalSetup(unittest.TestCase):
    def setUp(self):
        self.origin='https://abcdefghijklmnop.gpb.lambda-web.us-east-1.on.aws'
        self.expires='1803927600'
        self.values=dict(PortalMode='enabled',CheckerEnabled='true',PortalExpiresAt=self.expires,PublicOrigin=self.origin)
        self.final=dict(StackStatus='UPDATE_COMPLETE',values=self.values)
        self.operator=Mock(STACK='portal',GOOGLE_SECRET_NAME='jdu/web-portal/infrastructure-classroom/google-oauth')
        self.operator.read_stack.side_effect=[None,self.final]
        self.operator.stack_parameters.side_effect=lambda stack:stack['values']
        self.operator.prepare.return_value=self.origin
        self.operator.get_portal_url.return_value=self.origin
        self.sm=Mock()
        self.sm.exceptions=SimpleNamespace(ResourceNotFoundException=MissingSecret)
        self.sm.describe_secret.side_effect=MissingSecret
        self.session=Mock()
        self.session.client.side_effect=lambda name:self.sm if name=='secretsmanager' else Mock()

    def run_setup(self,lang='ja'):
        return setup.setup(self.operator,self.session,'123456789012','a'*40,self.expires,'teacher@jdu.uz','b'*64,lang)

    def test_new_classroom_completes_google_setup_activation_and_teacher_access_in_one_run(self):
        for lang in setup.TEXT:
            with self.subTest(lang=lang):
                self.setUp()
                out=io.StringIO()
                with patch.object(setup.sys.stdin,'isatty',return_value=True),patch('builtins.input',return_value='123-example.apps.googleusercontent.com') as prompt,contextlib.redirect_stdout(out):
                    self.assertEqual(self.run_setup(lang),self.origin)
                self.assertEqual(prompt.call_count,1)
                self.operator.configure_google_secret.assert_called_once_with(self.session,'123456789012',self.origin,
                    '123-example.apps.googleusercontent.com',secret_prompt=setup.TEXT[lang]['secret'],saved_message=setup.TEXT[lang]['stored'])
                self.operator.activate.assert_called_once_with(self.session,'123456789012','a'*40,self.origin,
                    self.operator.GOOGLE_SECRET_NAME,[],self.expires,'disabled')
                self.operator.approve_classroom_teacher.assert_called_once_with(self.session,'teacher@jdu.uz','b'*64)
                self.assertIn(setup.TEXT[lang]['complete'],out.getvalue())

    def test_ready_classroom_reuses_login_and_keeps_setup_noninteractive(self):
        self.operator.read_stack.side_effect=[self.final,self.final]
        with patch('builtins.input',side_effect=AssertionError('Unexpected prompt')),contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(self.run_setup(),self.origin)
        self.operator.refresh_enabled_portal.assert_called_once_with(self.session,'123456789012','a'*40,expires=self.expires)
        self.operator.configure_google_secret.assert_not_called()
        self.operator.activate.assert_not_called()

    def test_interrupted_setup_reuses_saved_credentials_and_preserves_test_login(self):
        closed=dict(StackStatus='UPDATE_COMPLETE',values=dict(self.values,PortalMode='closed',GoogleTestSecretArn='existing-test-secret'))
        self.operator.read_stack.side_effect=[closed,self.final]
        self.sm.describe_secret.side_effect=None
        with patch.object(setup.sys.stdin,'isatty',return_value=True),patch('builtins.input',return_value='') as prompt,contextlib.redirect_stdout(io.StringIO()):
            self.run_setup()
        self.assertEqual(prompt.call_args.args[0],setup.TEXT['ja']['callback'])
        self.operator.configure_google_secret.assert_not_called()
        self.assertEqual(self.operator.activate.call_args.args[-1],'existing-test-secret')

    def test_no_completion_or_teacher_grant_when_activation_is_incomplete(self):
        self.operator.read_stack.side_effect=[self.final,dict(self.final,values=dict(self.values,PortalMode='closed'))]
        out=io.StringIO()
        with contextlib.redirect_stdout(out),self.assertRaises(ValueError):
            self.run_setup()
        self.operator.approve_classroom_teacher.assert_not_called()
        self.assertNotIn('Complete:',out.getvalue())


if __name__=='__main__':unittest.main()

import io
from unittest.mock import patch

from burlap.common import set_dryrun, set_verbose
from burlap.notifier import deployment_notifier
from burlap.tests.base import TestCase


class DeploymentNotifierTests(TestCase):

    def test_send_email_uses_email_from_and_never_prints_the_login(self):
        """An SES-style login sends from email_from, and neither part of the login is printed."""
        set_dryrun(0)
        set_verbose(1)
        notifier = deployment_notifier
        notifier.env.email_host = 'email-smtp.us-east-1.amazonaws.com'
        notifier.env.email_host_user = 'SMTP-USERNAME'
        notifier.env.email_host_password = 'SMTP-PASSWORD'
        notifier.env.email_from = 'deployer@example.com'
        with patch('burlap.notifier.smtplib.SMTP') as smtp, patch('sys.stdout', new_callable=io.StringIO) as stdout:
            notifier.send_email('Subject', 'Body', recipient_list=['team@example.com'])

        server = smtp.return_value
        server.login.assert_called_once_with('SMTP-USERNAME', 'SMTP-PASSWORD')
        from_email, recipients, message = server.sendmail.call_args.args
        self.assertEqual((from_email, recipients), ('deployer@example.com', ['team@example.com']))
        self.assertIn('From: deployer@example.com', message)
        self.assertNotIn('SMTP-USERNAME', stdout.getvalue())
        self.assertNotIn('SMTP-PASSWORD', stdout.getvalue())

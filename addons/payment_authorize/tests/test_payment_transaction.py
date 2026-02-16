# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo.tests import tagged

from odoo.addons.payment_authorize.tests.common import AuthorizeCommon


@tagged('post_install', '-at_install')
class TestPaymentTransaction(AuthorizeCommon):
    def test_extract_reference_finds_transaction_by_invoice_number(self):
        """Test that webhook extracts reference from invoiceNumber."""
        self._create_transaction('direct')
        ref = self.env['payment.transaction']._extract_reference(
            'authorize', self.webhook_authcapture_data
        )
        self.assertEqual(ref, self.reference)

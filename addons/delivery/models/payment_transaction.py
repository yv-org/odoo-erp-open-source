# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import models
from odoo.exceptions import UserError


class PaymentTransaction(models.Model):
    _inherit = 'payment.transaction'

    def _post_process(self):
        """ Override of `payment` to confirm orders with the cash_on_delivery payment method and
        trigger a picking creation. """
        cod_pending_txs = self.filtered(
            lambda tx: tx.provider_id.custom_mode == 'cash_on_delivery' and tx.state == 'pending'
        )
        cod_pending_txs.sale_order_ids.filtered(
            lambda so: so.state == 'draft'
        ).with_context(send_email=True).action_confirm()
        super()._post_process()

    def _confirm_payment_on_delivery_and_post_process(self):
        delivered_txs, followup_txs, canceled_txs = self.browse(), self.browse(), self.browse()
        for tx in self:
            order = tx.sale_order_ids
            if len(order) > 1:
                raise UserError(
                    self.env._("A delivery transaction cannot apply to multiple sales orders.")
                )

            if not (last_tx := order.pending_delivery_transaction_ids._get_last()):
                raise UserError(self.env._("No transaction pending delivery found."))

            assert order.currency_id == last_tx.currency_id
            if order.currency_id.compare_amounts(order.amount_total, last_tx.amount):
                raise UserError(
                    self.env._(
                        "The initial amount authorized by the customer does not match the order"
                        "  total amount. Please consider creating a new payment link."
                        "\n\n- Order Total: %(order_total)s\n- Authorized Amount: %(tx_amout)s",
                        order_total=order.currency_id.format(order.amount_total),
                        tx_amount=order.currency_id.format(last_tx.amount),
                    )
                )

            if other_txs := order.pending_delivery_transaction_ids - last_tx:
                other_txs._set_canceled(
                    state_message=self.env._(
                        "Canceled in favor of transaction %(last_tx)s", last_tx=last_tx.display_name
                    )
                )
                canceled_txs |= other_txs

            delivered_tx, followup_tx = last_tx._compare_with_delivery_amount_or_split(order)
            delivered_txs |= delivered_tx
            followup_txs |= followup_tx

        delivered_txs._set_done()
        (delivered_txs + canceled_txs)._post_process()

        return delivered_txs

    def _compare_with_delivery_amount_or_split(self, order):
        self.ensure_one()
        assert order.currency_id == self.currency_id
        Tx = self.env['payment.transaction']

        last_followup_tx = self.child_transaction_ids._get_last() or self
        if not self.currency_id.compare_amounts(order.amount_on_delivery, last_followup_tx.amount):
            return last_followup_tx, Tx

        # The order was not entirely delivered. Split the last tx in two.
        last_followup_tx_vals = last_followup_tx.copy_data()[0]
        delivered_tx, followup_tx = Tx.create([
            {
                **last_followup_tx_vals,
                'reference': f"{self.reference}-{len(self.child_transaction_ids) + 1}",
                'amount': order.amount_on_delivery,
            },
            {
                **last_followup_tx_vals,
                'reference': f"{self.reference}-{len(self.child_transaction_ids) + 2}",
                'amount': order.amount_total - order.amount_paid - order.amount_on_delivery,
            },
        ])
        self.child_transaction_ids |= delivered_tx + followup_tx

        if last_followup_tx != self:
            last_followup_tx._set_canceled(
                state_message=self.env._(
                    "Canceled in favor of transaction %(delivered_tx)s",
                    delivered_tx=delivered_tx.display_name,
                )
            )

        return delivered_tx, followup_tx

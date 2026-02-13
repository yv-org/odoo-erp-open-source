# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models
from odoo.fields import Command, Domain


class PayOnDelivery(models.TransientModel):
    _name = 'pay.on.delivery'

    picking_ids = fields.Many2many('stock.picking', required=True)
    next_picking_id = fields.Many2one('stock.picking', compute='_compute_next_picking_id')
    amount_on_delivery = fields.Float(related='next_picking_id.amount_on_delivery')
    currency_id = fields.Many2one(related='next_picking_id.sale_id.currency_id')

    @api.depends_context('payment_confirmed_picking_ids')
    def _compute_next_picking_id(self):
        pickings_pending_confirmation = self.picking_ids.filtered_domain(
            Domain([
                ('id', 'not in', self.env.context.get('payment_confirmed_picking_ids', [])),
                ('sale_id.pending_delivery_transaction_ids', '!=', False),
            ])
        )
        for wizard in self:
            wizard.next_picking_id = (wizard.picking_ids & pickings_pending_confirmation)[:1]

    def _open_pay_on_delivery_form(self, pickings=None):
        assert bool(self) ^ bool(pickings), "Should be called with either `self` or `pickings`"

        wizard = self or self.create({'picking_ids': [Command.set(pickings.ids)]})
        wizard.ensure_one()

        # While the pickings are not all confirmed, keep poping new confirmation wizard.
        if not wizard.next_picking_id:
            return True
        return {
            'name': self.env._("Pay on Delivery"),
            'type': 'ir.actions.act_window',
            'res_model': 'pay.on.delivery',
            'view_mode': 'form',
            'target': 'new',
            'res_id': wizard.id,
            'context': wizard.env.context,
        }

    def action_confirm_next_payment_and_validate_pickings(self):
        confirmed_self = self.with_context(
            payment_confirmed_picking_ids=[self.next_picking_id.id]
            + self.env.context.get('payment_confirmed_picking_ids', [])
        )
        next_action = confirmed_self._open_pay_on_delivery_form()

        if next_action is True:
            # All the pickings are now confirmed, continue the validation process.
            next_action = confirmed_self.picking_ids.button_validate()
        return next_action

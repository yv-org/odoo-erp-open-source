# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import fields, models, api


class HrWorkLocation(models.Model):
    _name = 'hr.work.location'
    _description = "Work Location"
    _order = 'name'

    active = fields.Boolean(default=True)
    name = fields.Char(string="Work Location", required=True)
    company_id = fields.Many2one('res.company', required=True, default=lambda self: self.env.company)
    location_type = fields.Selection([
        ('home', 'Home'),
        ('office', 'Office'),
        ('other', 'Other')], string='Icon', default='office', required=True)
    address_id = fields.Many2one('res.partner', string="Work Address", check_company=True)
    location_number = fields.Char()

    # Computed field
    # Following the refactor of the selection_badge component, all badge field types
    # (many2one, selection, etc.) were unified. To simplify the many2one
    # implementation, the component now only supports a related_icon_field to
    # retrieve each record's icon. Icons can no longer be defined directly in the views (XML),
    # so this computed field provides the required value.
    icon = fields.Char(compute='_compute_icon')

    @api.depends('location_type')
    def _compute_icon(self):
        for record in self:
            if record.location_type == 'office':
                record.icon = 'fa-building-o'
            elif record.location_type == 'home':
                record.icon = 'fa-home'
            else:
                record.icon = None

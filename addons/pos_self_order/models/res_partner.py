# Part of Odoo. See LICENSE file for full copyright and licensing details.
import math

from odoo import api, models


class ResPartner(models.Model):
    _inherit = 'res.partner'

    @api.model
    def _load_pos_self_data_domain(self, data, config):
        return False

    def write(self, vals):
        res = super().write(vals)
        if any(field in vals for field in ['street', 'zip', 'city', 'state_id', 'country_id']):
            delivery_from_partners = self.env['pos.preset'].sudo().search([
                ('delivery_from_partner_id', 'in', self.ids)
            ]).delivery_from_partner_id
            (self & delivery_from_partners).geo_localize()
        return res

    def _compute_partner_distance(self, partner2):
        """ copied from webisite_sale_collect/utils.py """
        R = 6371  # The radius of Earth.
        lat1, long1 = self.partner_latitude, self.partner_longitude
        lat2, long2 = partner2.partner_latitude, partner2.partner_longitude
        dlat = math.radians(lat2 - lat1)
        dlong = math.radians(long2 - long1)
        arcsin = (
            math.sin(dlat / 2) * math.sin(dlat / 2)
            + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2))
            * (math.sin(dlong / 2) * math.sin(dlong / 2))
        )
        return 2 * R * math.atan2(math.sqrt(arcsin), math.sqrt(1 - arcsin))

from odoo import models, api, fields, _
from odoo.exceptions import ValidationError


class PosPreset(models.Model):
    _inherit = "pos.preset"

    available_in_self = fields.Boolean(string='Available in self', default=False)
    service_at = fields.Selection(
        [("counter", "Pickup zone"), ("table", "Table"), ("delivery", "Delivery")],
        string="Service at",
        default="counter",
        required=True,
    )
    delivery_from_partner_id = fields.Many2one(
        comodel_name="res.partner",
        string="Delivery From",
        default=lambda self: self.env.company.partner_id,
    )
    delivery_max_distance_km = fields.Float(
        string="Max Delivery Distance (km)",
        default=10.0,
        help="Maximum delivery distance in kilometers.",
    )
    delivery_product_id = fields.Many2one(
        comodel_name="product.template",
        string="Delivery Product",
        default=lambda self: self.env.ref(
            "pos_self_order.product_delivery_template", raise_if_not_found=False
        ),
        help="Product used for delivery fees in self order.",
    )
    delivery_product_price = fields.Float(
        string="Delivery Price",
        related="delivery_product_id.list_price",
        readonly=False,
    )
    free_delivery_min_amount = fields.Float(
        string="Free Delivery From",
        help="Delivery is free when the order total reaches this amount.",
    )
    mail_template_id = fields.Many2one(
        string="Email Confirmation",
        comodel_name='mail.template',
        domain="[('model', '=', 'pos.order')]",
    )

    def write(self, vals):
        res = super().write(vals)
        if 'delivery_from_partner_id' in vals:
            partners = self.delivery_from_partner_id.filtered(lambda p: p.id)
            partners.geo_localize()
            if partners.filtered(lambda p: p.partner_latitude is False or p.partner_longitude is False):
                raise ValidationError(_("The selected delivery address is not valid. Please choose another address."))
        return res

    # will be overridden.
    @api.model
    def _load_pos_self_data_domain(self, data, config):
        return ['|', ('id', '=', config.default_preset_id.id), '&', ('available_in_self', '=', True), ('id', 'in', config.available_preset_ids.ids)]

    @api.model
    def _load_pos_self_data_fields(self, config):
        params = super()._load_pos_self_data_fields(config)
        params.extend(['service_at', 'mail_template_id', 'free_delivery_min_amount'])
        return params
    
    @api.model
    def _load_pos_data_fields(self, config):
        params = super()._load_pos_data_fields(config)
        params.extend(['mail_template_id', 'free_delivery_min_amount'])
        return params

    def _can_return_content(self, field_name=None, access_token=None):
        if field_name in ["image_128", "image_512"]:
            return True
        return super()._can_return_content(field_name, access_token)

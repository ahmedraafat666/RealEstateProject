from odoo import models, api, fields
from odoo.exceptions import ValidationError


class ResPartner(models.Model):
    _inherit = 'res.partner'

    property_id = fields.Many2one(
        'property',
        string='Property',
    )
    # price = fields.Float(compute='_compute_price', string='Price', store=1)
    price = fields.Float(related='property_id.selling_price', string='Price')

    # @api.depends('property_id')
    # def _compute_price(self):
    #     for rec in self:
    #         rec.price = rec.property_id.selling_price

from odoo import models, api, fields
from odoo.exceptions import ValidationError


class Owner(models.Model):
    _name = 'owner'

    name = fields.Char(required=1)
    phone = fields.Char(required=1)
    address = fields.Char(required=1)
    property_ids = fields.One2many('property', 'owner_id')

    _sql_constraints = [
        ('unique_name', 'unique(name)', "This Name Is Exist"),
    ]
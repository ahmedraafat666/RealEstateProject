from odoo import models, api, fields
from odoo.exceptions import ValidationError


class Tag(models.Model):
    _name = 'tag'

    name = fields.Char(required=1)
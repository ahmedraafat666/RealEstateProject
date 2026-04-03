from odoo import models, api, fields
from odoo.exceptions import ValidationError


class Client(models.Model):
    _name = 'client'
    _inherit = 'owner'
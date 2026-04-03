from odoo import api, fields, models, tools

class Building(models.Model):
    _name = 'building'
    _description = 'Building Record'
    _inherit = ['mail.thread','mail.activity.mixin']
    _rec_name = 'code'

    number = fields.Integer('Building Number')
    code = fields.Char('Building Code')
    description = fields.Text('Building Description')
    name = fields.Char('Building Name')
    active = fields.Boolean(default=True)

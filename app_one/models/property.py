from datetime import timedelta
from email.policy import default

from odoo import models, api, fields, _
from odoo.exceptions import ValidationError


class Property(models.Model):
    _name = 'property'
    _description = 'Property'

    name = fields.Char(required=True)
    ref = fields.Char(default='New', readonly=True)
    description = fields.Text()

    postcode = fields.Char()
    date_availability = fields.Date()
    expected_selling_date = fields.Date()
    is_late = fields.Boolean(default=False)

    expected_price = fields.Float()
    selling_price = fields.Float()

    diff = fields.Float(compute='_compute_diff', store=True)

    bedrooms = fields.Integer()
    living_area = fields.Integer()
    facades = fields.Integer()

    garage = fields.Boolean()
    garden = fields.Boolean()
    garden_area = fields.Integer()

    garden_orientation = fields.Selection([
        ('south', 'South'),
        ('north', 'North'),
        ('west', 'West'),
        ('east', 'East'),
    ], default='south')

    owner_id = fields.Many2one('owner')
    tag_ids = fields.Many2many('tag')

    owner_address = fields.Char(related='owner_id.address', readonly=False, store=True)
    owner_phone = fields.Char(related='owner_id.phone', readonly=False, store=True)
    create_time = fields.Datetime(default=fields.Datetime.now())
    next_time = fields.Datetime(compute='_compute_next_time')

    state = fields.Selection([
        ('draft', 'Draft'),
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('closed', 'Closed'),
    ], default='draft')

    active = fields.Boolean(default=True)

    @api.depends('create_time')
    def _compute_next_time(self):
        for rec in self:
            if rec.create_time:
                rec.next_time = rec.create_time + timedelta(hours=6)
            else:
                rec.next_time = False

    line_ids = fields.One2many('property.line', 'property_id', string='Lines')

    _sql_constraints = [
        ('unique_name', 'unique(name)', 'This Name Already Exists')
    ]

    # -------------------------------
    # Compute Methods
    # -------------------------------

    @api.depends('expected_price', 'selling_price')
    def _compute_diff(self):
        for rec in self:
            rec.diff = rec.expected_price - rec.selling_price

    # -------------------------------
    # Onchange
    # -------------------------------

    @api.onchange('expected_price')
    def _onchange_expected_price(self):
        if self.expected_price and self.expected_price < 0:
            return {
                'warning': {
                    'title': 'Warning',
                    'message': 'Expected price cannot be negative',
                }
            }

    # -------------------------------
    # Constraints
    # -------------------------------

    @api.constrains('bedrooms')
    def _check_bedrooms_greater_zero(self):
        for rec in self:
            if rec.bedrooms < 0:
                raise ValidationError('Bedrooms must be greater than 0')

    # -------------------------------
    # State Management
    # -------------------------------

    def change_state(self, new_state):
        for rec in self:
            old_state = rec.state
            rec.state = new_state
            rec.create_history_record(old_state, new_state)

    def action_draft(self):
        for rec in self:
            rec.create_history_record(rec.state, 'draft')
            rec.state = 'draft'

    def action_pending(self):
        for rec in self:
            rec.create_history_record(rec.state, 'pending')
            rec.state = 'pending'

    def action_confirmed(self):
        for rec in self:
            rec.create_history_record(rec.state, 'confirmed')
            rec.state = 'confirmed'

    def action_closed(self):
        for rec in self:
            rec.create_history_record(rec.state, 'closed')
            rec.state = 'closed'

    # -------------------------------
    # Scheduled Action
    # -------------------------------

    def check_expected_selling_date(self):
        properties = self.search([])
        for rec in properties:
            if rec.expected_selling_date and rec.expected_selling_date < fields.Date.today():
                rec.is_late = True


    # -------------------------------
    # Sequence Creation
    # -------------------------------

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('ref', 'New') == 'New':
                vals['ref'] = self.env['ir.sequence'].next_by_code('property_seq') or 'New'
        return super(Property, self).create(vals_list)

    # -------------------------------
    # History Creation
    # -------------------------------

    def create_history_record(self, old_state, new_state, reason=""):
        for rec in self:
            rec.env['property.history'].create({
                'user_id': rec.env.user.id,
                'property_id': rec.id,
                'old_state': old_state,
                'new_state': new_state,
                'reason': reason or "",
                'line_ids': [(0, 0, {
                    'description': line.description,
                    'area': line.area
                }) for line in rec.line_ids],
            })
    # -------------------------------
    # Wizard Action
    # -------------------------------

    def action_open_change_state_wizard(self):
        return {
            'name': 'Change State',
            'type': 'ir.actions.act_window',
            'res_model': 'change.state',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_property_id': self.id,
                'default_state': self.state,
            }
        }

    def action_open_related_owner(self):
        action = self.env['ir.actions.actions']._for_xml_id('app_one.owner_action')
        view_id = self.env.ref('app_one.owner_view_form').id  # ✅ added .id
        action['res_id'] = self.owner_id.id
        action['views'] = [[view_id, 'form']]
        return action


class PropertyLine(models.Model):
    _name = 'property.line'
    _description = 'Property Line'

    property_id = fields.Many2one('property', ondelete='cascade')
    area = fields.Float()
    description = fields.Char()
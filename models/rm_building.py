from odoo import models, fields, api
from datetime import date
from odoo.exceptions import ValidationError
from .utils import check_plan_limit


class RmBuilding(models.Model):
    _name = 'rm.building'
    _description = 'Building Management'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string="Building Name", required=True)
    address = fields.Text(string="Address")
    building_type = fields.Selection([
        ('building', 'Building'),
        ('house', 'House')
    ], string="Type", default="building")
    total_count = fields.Float(compute="_total_portions_count")
    portion_ids = fields.One2many('rm.portion', 'building_id', string="Portions")
    owner_id = fields.Many2one('res.users', string="Landlord", default=lambda self: self.env.user)

    @api.model_create_multi
    def create(self,vals_list):
        for vals in vals_list:
            check_plan_limit(self.env.user,self,'max_buildings','Your {plan} plan only allow {limit} Buildings.','owner_id')
        return super(RmBuilding,self).create(vals_list)
    
    @api.depends('portion_ids')
    def _total_portions_count(self):
        for rec in self:
            rec.total_count = len(rec.portion_ids)
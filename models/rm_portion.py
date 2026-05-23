from odoo import models, fields, api, _
from datetime import date
from odoo.exceptions import ValidationError
from .utils import check_plan_limit

class RmPortion(models.Model):
    _name = 'rm.portion'
    _description = 'Building Portion'

    name = fields.Char(string="Portion Name/Number", required=True)
    building_id = fields.Many2one('rm.building', string="Building", ondelete='cascade')
    floor = fields.Char(string="Floor")
    size = fields.Char(string="Size (sqft)")
    rooms = fields.Integer(string="Rooms")
    washrooms = fields.Integer(string="Washrooms")
    kitchen = fields.Char(string="Kitchen")
    balcony = fields.Boolean(string="Balcony",default=False)
    rent_price = fields.Float(string="Monthly Rent")

    is_occupied = fields.Boolean(string="Occupied", default=False)
    owner_id = fields.Many2one('res.users', string="Landlord", default=lambda self: self.env.user)

    @api.model_create_multi
    def create(self,vals_list):
        for vals in vals_list:
            check_plan_limit(self.env.user,self,'max_portions','Your {plan} plan only allow {limit} Portions.','owner_id')
        return super(RmPortion,self).create(vals_list)
    

    @api.constrains('name','building_id')
    def _check_unique_portion_name(self):
        for record in self:
            if record.name and record.building_id:
                domain = [

                    ('name','=', record.name),
                    ('building_id', '=', record.building_id.id)
                ]

                if record._origin.id:
                    domain.append(('id', '!=', record._origin.id))
                
                duplicate = self.search(domain)

                if duplicate:
                    raise ValidationError(_('Alert: There is already a portion named "%s" in this building!') % record.name)
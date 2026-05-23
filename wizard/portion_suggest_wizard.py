from odoo import fields,models,api
from odoo.exceptions import UserError

SIZE_MIN_MARGIN = 0.9
SIZE_MAX_MARGIN = 1.1
RENT_MIN_MARGIN = 0.8
RENT_MAX_MARGIN = 1.2

class PortionSuggestWizard(models.TransientModel):
    _name = 'portion.suggest.wizard'
    _description = 'Suggest Portion for Tenant'

    floor_number = fields.Char(string="Which Floor")
    size_sqft = fields.Char(string="What Size (sqft)")
    min_rooms = fields.Integer(string="Minimum Rooms")
    min_washrooms = fields.Integer(string="Minimum Washrooms")
    min_kitchens = fields.Integer("Minimum Kitchen")
    balcony = fields.Boolean(string="Balcony")
    max_rent = fields.Float(string="Maximum Budget")
    tenant_id = fields.Many2one('rm.tenant',string="Tenant")


    def action_find_and_assign(self):
        try:
            size_val = float(self.size_sqft)
            rent_val = float(self.max_rent)
        except:
            UserError('Just write the numbers in size and budget!')

        size_min = size_val * SIZE_MIN_MARGIN
        size_max = size_val * SIZE_MAX_MARGIN

        rent_min = rent_val * RENT_MIN_MARGIN
        rent_max = rent_val * RENT_MAX_MARGIN

        match = self.env['rm.portion'].search([

            ('is_occupied', '=', False),
            ('floor','=',self.floor_number),
            ('size', '>=', size_min),
            ('size', '<=', size_max),
            ('rooms', '>=' ,self.min_rooms),
            ('washrooms','>=',self.min_washrooms),
            ('kitchen','>=',self.min_kitchens),
            ('balcony','=',self.balcony),
            ('rent_price', '>=', rent_min),
            ('rent_price', '<=', rent_max),
            
        
        ],limit=1,order="rent_price asc")

        if match:
            self.tenant_id.write({

                'portion_id':match.id,
                'building_id':match.building_id.id,
                'rent_amount':match.rent_price,

            })
            match.write({'is_occupied':True})

            return {

                'effect': {

                    'fadeout':'slow',
                    'message':f'Congratulations! Found {match.name} for your tenant.',
                    'type': 'rainbow_man',

                }
            }
        
        else:
            raise UserError("Sorry! No portion found matching these requirements.")

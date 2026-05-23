from odoo import models, fields, api, _
from datetime import date
from odoo.exceptions import ValidationError
from .utils import check_plan_limit

class RmTenant(models.Model):
    _name = 'rm.tenant'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = 'Tenant Information'

    user_id = fields.Many2one('res.users', string="Landlord", default=lambda self: self.env.user)
    name = fields.Char(string="Full Name", required=True, tracking=True)
    cnic = fields.Char(string="CNIC Number")
    phone = fields.Char(string="Phone")
    email = fields.Char(string="Email")
    image = fields.Binary(string="Photo",attachment=True)

    building_id = fields.Many2one('rm.building', string="Building")
    portion_id = fields.Many2one('rm.portion', string="Portion", domain="[('building_id', '=', building_id), ('is_occupied', '=', False)]")

    rent_amount = fields.Float(string="Monthly Rent",compute="_compute_rent_amount",store=True,readonly=False)
    tax_amount = fields.Float("Tax (10%)", compute='_compute_tax_amount', store=True, readonly=False)
    rent_due_day = fields.Integer(string="Rent Due Day (1-28)", default=1)
    move_in_date = fields.Date(string="Move-in Date", default=fields.Date.today)
    rent_record_ids = fields.One2many('rm.rent.record', 'tenant_id', string="Rent History")

    @api.model
    def _cron_generate_monthly_rent_records(self):
        today = date.today()
        first_day_of_month = today.replace(day=1)

        tenants = self.search([])

        for tenant in tenants:

            existing_record = self.env['rm.rent.record'].search([

                ('tenant_id', '=',tenant.id),
                ('month','=',first_day_of_month)

            ])

            if not existing_record:
                self.env['rm.rent.record'].create({

                    'tenant_id':tenant.id,
                    'month':first_day_of_month,
                    'amount':tenant.rent_amount,
                    'is_paid':False
                })

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            check_plan_limit(self.env.user, self, 'max_tenants', "Your {plan} plan only allows {limit} tenants .", 'user_id')
        return super(RmTenant, self).create(vals_list)

    def action_view_rent_history(self):
        return {
            'name': 'Rent Records',
            'type': 'ir.actions.act_window',
            'res_model': 'rm.rent.record',
            'view_mode': 'list,form',
            'domain': [('tenant_id', '=', self.id)],
        }
    
    @api.depends('rent_amount')
    def _compute_tax_amount(self):
        for rec in self:
            rec.tax_amount = rec.rent_amount * 0.10 if rec.rent_amount else 0.0

    @api.constrains('rent_amount')
    def _check_rent_amount(self):
        for rec in self:
            if rec.rent_amount <=0:
                raise ValidationError("Rent cannot be zero or negative!")
            

    @api.constrains('phone')
    def _check_phone_num(self):
        for rec in self:
            if rec.phone and len(rec.phone) != 11:
                raise ValidationError("The mobile number must be a full 11 digits!")

    
    @api.model
    def create(self,vals):
        if 'name' in vals:
            vals['name'] = vals['name'].title()

        tenant = super(RmTenant,self).create(vals)

        if tenant.portion_id:
            tenant.portion_id.is_occupied = True
        
        return tenant
    
    def write(self,vals):
        
        if 'portion_id' in vals and not vals.get('portion_id'):
            if self.portion_id:
                self.portion_id.is_occupied = False
        
        if 'portion_id' in vals and vals.get('portion_id'):
            if self.portion_id:
                self.portion_id.is_occupied = False
            
            new_portion = self.env['rm.portion'].browse(vals.get('portion_id'))
            new_portion.is_occupied = True

        return super(RmTenant,self).write(vals)

    

    def action_vacate_portion(self):
        for rec in self:
            if rec.portion_id:
                rec.portion_id.is_occupied = False

                rec.write({

                    'portion_id':False,
                    'building_id':False
                })
            
        return {
            
            'effect': {
            'fadeout': 'slow',
            'message': 'Portion is now Available! Great Job.',
            'type': 'rainbow_man',
        }
    }



    def action_open_suggestion_wizard(self):
        return {

            'name':'Find Best Portion',
            'type':'ir.actions.act_window',
            'res_model':'portion.suggest.wizard',
            'view_mode': 'form',
            'target':'new',
            'context':{'default_tenant_id':self.id}

        }
    
    @api.constrains('cnic')
    def _check_unique_cnic(self):
        for record in self:
            if record.cnic:
                domain = [('cnic', '=', record.cnic)]

                if record._origin.id:
                    domain.append(('id', '!=', record._origin.id))

                duplicate_count = self.search_count(domain)

                if duplicate_count > 0:
                    raise ValidationError(_(
                    'The CNIC "%s" is already registered with another tenant. '
                    'Please check the number or search for the existing record.'
                ) % record.cnic)
    
    @api.constrains('phone')
    def _check_unique_phone(self):
        for record in self:
            if record.phone:
                domain = [('phone', '=', record.phone)]

                if record._origin.id:
                    domain.append(('id','!=',record._origin.id))
                
                duplicate_count = self.search_count(domain)

                if duplicate_count > 0:
                    raise ValidationError(_(
                    'The Phone Number "%s" is already registered with another tenant. '
                    'Please check the number or search for the existing record.'
                ) % record.phone)

    @api.constrains('email')
    def _check_unique_email(self):
        for record in self:
            if record.email:
                domain = [('email', '=', record.email)]

                if record._origin.id:
                    domain.append(('id','!=',record._origin.id))
                
                duplicate_count = self.search_count(domain)

                if duplicate_count > 0:
                    raise ValidationError(_(
                    'The Email "%s" is already registered with another tenant. '
                    'Please check the number or search for the existing record.'
                ) % record.email)

    @api.depends('portion_id')
    def _compute_rent_amount(self):
        for record in self:
            if record.portion_id:
                record.rent_amount = record.portion_id.rent_price



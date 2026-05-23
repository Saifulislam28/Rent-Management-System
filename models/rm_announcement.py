from odoo import models, fields, api
from datetime import date
from odoo.exceptions import ValidationError
from .utils import check_plan_limit

class RmAnnouncement(models.Model):
    _name = 'rm.announcement'
    _description = 'Landlord Announcements'
    _inherit = ['mail.thread','mail.activity.mixin']

    user_id = fields.Many2one('res.users', string="Landlord", default=lambda self: self.env.user)
    name = fields.Char(string="Title",required=True)
    message = fields.Html(string="Announcement Content",required=True)
    date_sent = fields.Datetime(string="Sent On",default=fields.Datetime.now)

    target_type = fields.Selection([

        ('all','All Tenants'),
        ('building','Specific Building'),
        ('portion','Specific Portion'),
        ('single','Single Tenant'),
    ],string="Send To",default='all',required=True)

    building_id = fields.Many2one('rm.building',string="Select Building")
    portion_id = fields.Many2one('rm.portion',string="Select Portion")
    tenant_id = fields.Many2one('rm.tenant',string="Select Tenant")

    state = fields.Selection([

        ('draft','Draft'),
        ('sent','Sent')
    ],default='draft')

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            check_plan_limit(self.env.user, self, 'max_announcements', "Your {plan} plan only allows {limit} Announcements.", 'user_id')
        return super(RmAnnouncement, self).create(vals_list)

    def action_send_announcement(self):
        tenant_obj = self.env['rm.tenant']
        domain = [('email','!=', False)]

        if self.target_type == 'building':
            domain.append(('building_id','=',self.building_id.id))
        elif self.target_type == 'portion':
            domain.append(('portion_id','=',self.portion_id.id))
        elif self.target_type == 'single':
            domain.append(('id','=',self.tenant_id.id))
        

        tenants = tenant_obj.search(domain)

        template = self.env.ref('Rent_Management_System.email_template_announcement')
        for tenant in tenants:
            template.send_mail(self.id, force_send=True, email_values={'email_to': tenant.email})
        
        self.state = 'sent'






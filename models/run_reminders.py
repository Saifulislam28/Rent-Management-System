from odoo import fields, models, api
from datetime import date

class RmTenant(models.Model):
    _inherit = 'rm.tenant'

    @api.model
    def _cron_send_rent_reminders(self):
        today = date.today()
        tenants = self.search([('email', '!=', False)])
         
        for tenant in tenants:
            due_date = date(today.year, today.month, min(tenant.rent_due_day, 28))
            days_left = (due_date - today).days

            if days_left in [5, 1, 0]:
                template = self.env.ref('Rent_Management_System.email_template_rent_reminder', raise_if_not_found=False)
                if template:
                    template.send_mail(tenant.id, force_send=True)
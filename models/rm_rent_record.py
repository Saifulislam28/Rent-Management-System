from odoo import models, fields, api
from datetime import date
from odoo.exceptions import ValidationError

class RmRentRecord(models.Model):
    _name = 'rm.rent.record'
    _description = 'Rent Payment Records'

    user_id = fields.Many2one('res.users', default=lambda self: self.env.user, required=True)
    tenant_id = fields.Many2one('rm.tenant', string="Tenant", ondelete='cascade')   
    month = fields.Date(string="Month", required=True)
    amount = fields.Float(string="Amount Due")
    is_paid = fields.Boolean(string="Paid Status", default=False)
    paid_date = fields.Date(string="Paid On")

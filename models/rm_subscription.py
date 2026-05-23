from odoo import models, fields, api
from datetime import date
from odoo.exceptions import ValidationError

class RmSubscriptionPlan(models.Model):
    _name = 'rm.subscription.plan'
    _description = 'Subscription'

    name = fields.Char(string="Plan Name",required=True)
    max_buildings = fields.Integer(string="Max Buildings")
    max_portions = fields.Integer(string="Max Portions")
    max_tenants = fields.Integer(string="Max Tenants")
    max_announcements = fields.Integer(string="Max Announcements")


class ResUser(models.Model):
    _inherit = 'res.users'
    plan_id = fields.Many2one('rm.subscription.plan', string="Current Plan")
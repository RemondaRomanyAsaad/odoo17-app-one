from odoo import models,fields
class Owner(models.Model):
     _name = 'owner'

     name = fields.Char()
     phone = fields.Char()
     address = fields.Char()
     property_ids = fields.One2many(comodel_name='property',inverse_name='owner_id')
     user_id = fields.Many2one('res.users', string="User")
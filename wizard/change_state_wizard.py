from odoo import fields, models

class ChangeState(models.TransientModel):
    _name = 'change.state'
    _description = 'Change State Wizard'

    property_id = fields.Many2one('property', string="Property")
    state = fields.Selection([
        ('draft', 'Draft'),
        ('pending', 'Pending'),
    ], default="draft",)
    reason = fields.Char(string="Reason")


    def action_confirm(self):
        # print('action_confirm executed and state changed!')
        if self.property_id.state == 'close':
          self.property_id.state = self.state
          self.property_id.create_history_record=('closed',self.state,self.reason)
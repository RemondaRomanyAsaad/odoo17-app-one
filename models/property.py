from odoo import models, fields, api
from odoo.exceptions import ValidationError

class Property(models.Model):
    _name = 'property'
    _description = 'Property Record'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    ref = fields.Char(default='New', readonly=True)
    name = fields.Char(required=True, default='New', size=12, translate=True)
    description = fields.Text(tracking=True)
    postcode = fields.Char(required=True)
    date_availability = fields.Date(tracking=True)
    expected_selling_date = fields.Date(tracking=True)
    expected_price = fields.Float()
    selling_price = fields.Float()
    diff = fields.Float(compute='_compute_diff', store=True, readonly=False)
    bedrooms = fields.Integer()
    living_area = fields.Integer()
    facades = fields.Integer()
    garage = fields.Boolean()
    garden = fields.Boolean()
    garden_area = fields.Integer()
    garden_orientation = fields.Selection([
        ('north', 'North'),
        ('south', 'South'),
        ('east', 'East'),
        ('west', 'West'),
    ],
        default='north',
    )
    owner_id = fields.Many2one('owner')
    tag_ids = fields.Many2many('tag')
    owner_address = fields.Char(related='owner_id.address', readonly=True)
    owner_phone = fields.Char(related='owner_id.phone', readonly=False)
    # create_time = fields.Datetime(string="Create Time", default=fields.Datetime.now) في مشكله ف الديت تايم مش شغال
    state = fields.Selection([
        ('draft', 'Draft'),
        ('pending', "Pending"),
        ('sold', 'sold'),
        ('closed', 'Closed')

    ], default='draft')

    _sql_constraints = [
        ('unique_name', 'unique(name)', 'This name already exists!')
    ]
    line_ids = fields.One2many('property.line', 'property_id')
    active = fields.Boolean(default=True)

    # Depends on
    @api.depends('expected_price', 'selling_price')
    def _compute_diff(self):
        for rec in self:
            print("inside _compute_diff")
            rec.diff = rec.expected_price - rec.selling_price

    @api.onchange('expected_price')
    def _onchange_expected_price(self):
        for rec in self:
            print("inside _onchange_expected_price")
            return {
                'warning': {'title': 'warning', 'message': 'negative value.', 'type': 'notification'}
            }

    def action_draft(self):
        for rec in self:
            rec.create_history_record(rec.state, 'draft')
            print('inside draft state')
            rec.state = 'draft'

    def action_pending(self):
        for rec in self:
            rec.create_history_record(rec.state,'pending')
            print("inside action pending")
            rec.write({'state': 'pending'})

    def action_sold(self):
        for rec in self:
            rec.create_history_record(rec.state,'sold')
            print("inside action sold")
            rec.write({'state': 'sold'})

    def action_closed(self):
        for rec in self:
            rec.create_history_record(rec.state,'closed')
            rec.state = 'closed'

    def action(self):
        print(self.env['owner'].create({
            'name': 'remonda Romany',
            'phone':'010010010',}))


    # @api.model_create_multi       مش شغاله مع فيرجين 17
    # def create (self,vals):
    #     res = super(Property, self).create(vals)
    #     if res.ref=='New':
    #        res.ref=self.env['ir.sequence'].next_by_code('property_seq')
    #     return res
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('ref', 'New') == 'New':
                vals['ref'] = self.env['ir.sequence'].next_by_code('property_sec') or 'New'

        return super().create(vals_list)
        #


            # ****************************************************************************
            # @api.model
            # def check_expected_selling_date(self):
            #     # البحث فقط عن العقارات التي تجاوزت التاريخ ولم يتم وسمها بعد كمتأخرة
            #     # مع استبعاد العقارات المباعة أو المغلقة
            #     property_ids = self.search([
            #         ('expected_selling_date', '<', fields.Date.today()),
            #         ('state', 'not in', ['sold', 'closed']),
            #         ('is_late', '=', False)
            #     ])
            #
            #     # تحديث كل السجلات المتأخرة دفعة واحدة (أسرع بكثير)
            #     if property_ids:
            #         property_ids.write({'is_late': True})

    # @api.model
    # def check_expected_selling_date(self):
    #     property_ids=self.search([])
    #     for rec in property_ids:
    #       if rec.expected_selling_date and rec.expected_selling_date < fields.date.today():
    #           rec.is_late=True

    #
    # ***************************************************


    # @api.model_create_multi
    # def create(self, vals):
    #     res=super(Property,self).create(vals)
    #     print("inside create")
    #     return res
    #
    # @api.model
    # def _search(self, domain, offset=0, limit=None, order=None, access_rights_uid=None):
    #     res = super()._search(domain, offset=offset, limit=limit, order=order, access_rights_uid=access_rights_uid)
    #     print("inside research method")
    #     return res
    #
    # def write(self, vals):
    #     res=super(Property,self).write(vals)
    #     print("inside write create")
    #     return res
    #
    #
    # def unlink(self):
    #     res = super(Property, self).unlink()
    #     print("inside unlink create")
    #     return res

    @api.constrains('bedrooms')
    def _check_bedrooms_greater_zero(self):
        for record in self:
            if record.bedrooms == 0:
                raise ValidationError('please enter a valid number bedrooms')

    def create_history_record(self , old_state, new_state, reason=""):
        for rec in self:
            rec.env['property.history'].create({
                'user_id': rec.env.uid,
                'property_id': rec.id,
                'old_state': old_state,
                'new_state': new_state,
                'reason': reason or "",
                'line_ids':[(0,0,{'description': line.description, 'area': line.area}) for line in rec.line_ids],

            })
    def action_open_change_state_wizard(self):
        action = self.env['ir.actions.actions']._for_xml_id('app_one.action_change_state_wizard')
        action['context']={'default_property_id': self.id}
        return action
    def action_open_related_owner(self):
        action = self.env['ir.actions.actions']._for_xml_id('app_one.owner_action')
        view_id = self.env.ref("app_one.owner_view_form").id
        action['res_id']= self.owner_id.id
        action['views']= [[view_id,'form']]
        return action
    def property_xlsx_report(self):
        return{
            'type':'ir.actions.act_url',
            'url':f'/property/excel/report/{self.env.context.get("active_ids")}',
            'target': 'new'
        }

class PropertyLine(models.Model):
        _name = 'property.line'
        property_id = fields.Many2one('property')
        description = fields.Char()
        area = fields.Float()

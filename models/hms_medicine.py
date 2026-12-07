from odoo import api, fields, models


class HospitalMedicine(models.Model):
    """Master list of medicines available in the pharmacy, with stock
    tracking for dispensing against prescriptions."""
    _name = 'hospital.medicine'
    _description = 'Medicine'

    name = fields.Char(string='Medicine Name', required=True)
    code = fields.Char(string='Code', copy=False, readonly=True, default='New')
    unit_price = fields.Float(string='Unit Price')
    stock_qty = fields.Float(string='Stock Quantity')
    low_stock_threshold = fields.Float(string='Low Stock Threshold', default=10.0,
        help="Alert is raised when stock falls below this value.")
    is_low_stock = fields.Boolean(string='Low Stock', compute='_compute_is_low_stock', store=True)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('code', 'New') == 'New':
                vals['code'] = self.env['ir.sequence'].next_by_code(
                    'hospital.medicine') or 'New'
        return super().create(vals_list)

    @api.depends('stock_qty', 'low_stock_threshold')
    def _compute_is_low_stock(self):
        for medicine in self:
            medicine.is_low_stock = medicine.stock_qty < medicine.low_stock_threshold




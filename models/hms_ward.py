from odoo import fields, models


class HospitalWard(models.Model):
    """A hospital ward/room grouping, e.g. 'General Ward', 'ICU'."""
    _name = 'hospital.ward'
    _description = 'Hospital Ward'

    name = fields.Char(string='Name', required=True)
    floor = fields.Char(string='Floor')
    capacity = fields.Integer(string='Capacity', help='Total beds in this ward')
    bed_ids = fields.One2many('hospital.bed', 'ward_id', string='Beds')


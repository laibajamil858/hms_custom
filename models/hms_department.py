# -*- coding: utf-8 -*-
from odoo import fields, models


class HospitalDepartment(models.Model):
    """A hospital department, e.g. Cardiology, Neurology."""
    _name = 'hospital.department'
    _description = 'Hospital Department'

    name = fields.Char(string='Department Name', required=True)
    code = fields.Char(string='Department Code', help='Short code, e.g. CARD')

from odoo import api, fields, models


class HospitalInvoice(models.Model):
    """A standalone billing record matching Section 14.2 requirement specifications."""
    _name = 'hospital.invoice'
    _description = 'Hospital Invoice'

    patient_id = fields.Many2one('hospital.patient', string='Patient', required=True)
    source_appointment_id = fields.Many2one('hospital.appointment', string='Appointment')
    source_prescription_id = fields.Many2one('hospital.prescription', string='Prescription')
    source_lab_test_id = fields.Many2one('hospital.lab.test', string='Lab Test')

    invoice_line_ids = fields.One2many('hospital.invoice.line', 'invoice_id', string='Invoice Lines')

    # Required background dynamic lookup for fields.Monetary symbol displays
    currency_id = fields.Many2one('res.currency', default=lambda self: self.env.company.currency_id, string='Currency')

    # Monetary (computed) field exactly as defined in Section 14.2 guidelines
    amount_total = fields.Monetary(string='Total', compute='_compute_amount_total', store=True, currency_field='currency_id')

    payment_state = fields.Selection([
        ('unpaid', 'Unpaid'),
        ('partial', 'Partially Paid'),
        ('paid', 'Paid'),
    ], string='Payment Status', default='unpaid', tracking=True)

    @api.depends('invoice_line_ids.subtotal', 'patient_id.coverage_percentage')
    def _compute_amount_total(self):
        """Calculate line subtotals and apply patient percentage insurance discounts."""
        for invoice in self:
            gross_total = sum(invoice.invoice_line_ids.mapped('subtotal'))

            # Section 14.9 Insurance Handling discount conversion logic
            insurance_discount = 0.0
            if invoice.patient_id and invoice.patient_id.coverage_percentage:
                coverage = invoice.patient_id.coverage_percentage
                if 0.0 < coverage <= 100.0:
                    insurance_discount = gross_total * (coverage / 100.0)

            invoice.amount_total = gross_total - insurance_discount

    def action_mark_partial(self):
        self.write({'payment_state': 'partial'})

    def action_mark_paid(self):
        self.write({'payment_state': 'paid'})


class HospitalInvoiceLine(models.Model):
    """A single billable item on an invoice mapped to price monetary values."""
    _name = 'hospital.invoice.line'
    _description = 'Hospital Invoice Line'

    invoice_id = fields.Many2one('hospital.invoice', string='Invoice', required=True, ondelete='cascade')
    description = fields.Char(string='Description', required=True)
    quantity = fields.Float(string='Quantity', default=1.0)

    currency_id = fields.Many2one(related='invoice_id.currency_id', string='Currency')
    unit_price = fields.Monetary(string='Unit Price', currency_field='currency_id')
    subtotal = fields.Monetary(string='Subtotal', compute='_compute_subtotal', store=True, currency_field='currency_id')

    @api.depends('quantity', 'unit_price')
    def _compute_subtotal(self):
        for line in self:
            line.subtotal = line.quantity * line.unit_price

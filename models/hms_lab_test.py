from odoo import api, fields, models

class HospitalLabTest(models.Model):
    """A lab test ordered for a patient (Blood Test, X-Ray, MRI, ...)."""
    _name = 'hospital.lab.test'
    _description = 'Lab Test'

    test_code = fields.Char(string='Test Code', copy=False, readonly=True, default='New')
    patient_id = fields.Many2one('hospital.patient', string='Patient', required=True)
    doctor_id = fields.Many2one('hospital.doctor', string='Ordering Doctor')
    appointment_id = fields.Many2one('hospital.appointment', string='Appointment')
    test_name = fields.Char(string='Test Name', help='e.g. Blood Test, X-Ray, MRI')
    test_date = fields.Date(string='Test Date', default=fields.Date.context_today)
    result = fields.Text(string='Result', help='Filled once the result is ready')
    state = fields.Selection(
        [('ordered', 'Ordered'), ('in_progress', 'In Progress'),
         ('result_ready', 'Result Ready')],
        string='Status', default='ordered', tracking=True)

    @api.model
    def create(self, vals):
        if vals.get('test_code', 'New') == 'New':
            vals['test_code'] = self.env['ir.sequence'].next_by_code(
                'hospital.lab.test') or 'New'
        return super(HospitalLabTest, self).create(vals)

    def action_start_progress(self):
        for test in self:
            test.state = 'in_progress'

    def action_mark_result_ready(self):
        for test in self:
            test.state = 'result_ready'

    def action_create_invoice(self):
        self.ensure_one()
        invoice = self.env['hospital.invoice'].create({
            'patient_id': self.patient_id.id,
            'source_lab_test_id': self.id,
            'invoice_line_ids': [(0, 0, {
                'description': 'Lab Charges - %s' % (self.test_name or 'Lab Test'),
                'quantity': 1,
                'unit_price': 0.0,
            })],
        })
        return {
            'type': 'ir.actions.act_window',
            'name': 'Invoice',
            'res_model': 'hospital.invoice',
            'res_id': invoice.id,
            'view_mode': 'form',
        }


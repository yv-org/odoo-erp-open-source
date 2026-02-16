# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, tools, _


class HrLeaveEmployeeTypeReport(models.Model):
    _name = 'hr.leave.employee.type.report'
    _description = 'Time Off Summary / Report'
    _auto = False
    _order = "employee_id"

    employee_id = fields.Many2one('hr.employee', string="Employee", readonly=True)
    active_employee = fields.Boolean(readonly=True)
    number_of_days = fields.Float('Number of Days', readonly=True, aggregator="sum")
    number_of_hours = fields.Float('Number of Hours', readonly=True, aggregator="sum")
    department_id = fields.Many2one('hr.department', string='Department', readonly=True)
    manager_id = fields.Many2one(related="employee_id.parent_id", string="Manager", readonly=True)
    job_id = fields.Many2one(related="employee_id.current_version_id.job_id", string="Job Position", readonly=True)
    working_schedule = fields.Many2one(
        related="employee_id.current_version_id.resource_calendar_id",
        string="Working Schedule", readonly=True)
    work_entry_type_id = fields.Many2one("hr.work.entry.type", string="Time Off Type", readonly=True)
    holiday_status = fields.Selection([
        ('allocated', 'Allocated'),
        ('left', 'Left'),
    ])
    state = fields.Selection([
        ('cancel', 'Cancelled'),
        ('confirm', 'To Approve'),
        ('refuse', 'Refused'),
        ('validate1', 'Second Approval'),
        ('validate', 'Approved')
        ], string='Status', readonly=True)
    company_id = fields.Many2one('res.company', string="Company", readonly=True)

    def init(self):
        tools.drop_view_if_exists(self.env.cr, 'hr_leave_employee_type_report')

        self.env.cr.execute("""
            CREATE or REPLACE view hr_leave_employee_type_report as (
                SELECT row_number() over(ORDER BY leaves.employee_id) as id,
                leaves.employee_id as employee_id,
                leaves.active_employee as active_employee,
                leaves.number_of_days as number_of_days,
                leaves.number_of_hours as number_of_hours,
                leaves.department_id as department_id,
                leaves.work_entry_type_id as work_entry_type_id,
                leaves.holiday_status as holiday_status,
                leaves.state as state,
                leaves.company_id as company_id
                FROM (SELECT
                    allocation.employee_id as employee_id,
                    employee.active as active_employee,
                    SUM(allocation.number_of_days) AS number_of_days,
                    SUM(allocation.number_of_hours_display) AS number_of_hours,
                    v.department_id as department_id,
                    allocation.work_entry_type_id as work_entry_type_id,
                    'allocated' as holiday_status,
                    allocation.state as state,
                    allocation.employee_company_id as company_id
                FROM hr_leave_allocation as allocation
                INNER JOIN hr_employee as employee ON (allocation.employee_id = employee.id)
                LEFT JOIN hr_version v ON v.id = employee.current_version_id
                WHERE allocation.state = 'validate'
                GROUP BY
                    allocation.employee_id,
                    employee.active,
                    v.department_id,
                    allocation.work_entry_type_id,
                    allocation.state,
                    allocation.employee_company_id

                UNION ALL SELECT
                    allocation.employee_id AS employee_id,
                    employee.active AS active_employee,
                    SUM(allocation.number_of_days)
                        - COALESCE(leave_sum.number_of_days, 0) AS number_of_days,
                    SUM(allocation.number_of_hours_display)
                        - COALESCE(leave_sum.number_of_hours, 0) AS number_of_hours,
                    v.department_id AS department_id,
                    allocation.work_entry_type_id AS work_entry_type_id,
                    'left' AS holiday_status,
                    allocation.state AS state,
                    allocation.employee_company_id AS company_id
                FROM hr_leave_allocation allocation
                INNER JOIN hr_employee employee
                    ON allocation.employee_id = employee.id
                LEFT JOIN hr_version v
                    ON v.id = employee.current_version_id

                LEFT JOIN (
                    SELECT
                        employee_id,
                        work_entry_type_id,
                        SUM(number_of_days) AS number_of_days,
                        SUM(number_of_hours) AS number_of_hours
                    FROM hr_leave
                    WHERE state IN ('confirm', 'validate', 'validate1')
                    GROUP BY employee_id, work_entry_type_id
                ) leave_sum
                    ON leave_sum.employee_id = allocation.employee_id
                AND leave_sum.work_entry_type_id = allocation.work_entry_type_id

                WHERE allocation.state = 'validate'
                GROUP BY
                    allocation.employee_id,
                    employee.active,
                    v.department_id,
                    allocation.work_entry_type_id,
                    allocation.state,
                    allocation.employee_company_id,
                    leave_sum.number_of_days,
                    leave_sum.number_of_hours
                ) leaves
            );
        """)

    @api.model
    def action_time_off_analysis(self):
        domain = [('company_id', 'in', self.env.companies.ids)]
        if self.env.context.get('active_ids'):
            domain = [('employee_id', 'in', self.env.context.get('active_ids', [])),
                      ('state', '!=', 'cancel')]

        return {
            'name': _('Balance'),
            'type': 'ir.actions.act_window',
            'res_model': 'hr.leave.employee.type.report',
            'view_mode': 'pivot',
            'search_view_id': [self.env.ref('hr_holidays.view_search_hr_holidays_employee_type_report').id],
            'domain': domain,
            'help': _("""
                <p class="o_view_nocontent_empty_folder">
                    No Balance yet!
                </p>
                <p>
                    Why don't you start by <a type="action" class="text-link" name="%d">Allocating Time off</a> ?
                </p>
            """, self.env.ref("hr_holidays.hr_leave_allocation_action_form").id),
            'context': {
                'search_default_left_balance': True,
                'search_default_company': True,
                'search_default_employee': True,
                'group_expand': True,
            }
        }

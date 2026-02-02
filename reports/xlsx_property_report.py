from ast import literal_eval
from odoo import http
from odoo.http import request
import io
import xlsxwriter


class XlsxCoursesCompletedReport(http.Controller):
    @http.route('/property/excel/report/<string:property_ids>', type='http', auth='user')
    def download_property_completed_excel_report(self, property_ids, row_num=None):


        property_ids = request.env['property'].browse(literal_eval(property_ids))
        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output, {'in_memory': True})
        worksheet = workbook.add_worksheet('properties')

        header_format = workbook.add_format({'bold': True, 'bg_color': '#D3D3D3', 'border': 1, 'align': 'center'})
        string_format = workbook.add_format({'border': 1, 'align': 'center'})
        price_format = workbook.add_format({'num_format':'$#,##0,00', 'border': 1, 'align': 'center'})

        headers = [
      'name','postcode','selling price','garden'
        ]

        # Write headers to the worksheet
        for col_num, header in enumerate(headers):
            worksheet.write(0, col_num, header, header_format)
        row_num=1
        for prop in property_ids:
         worksheet.write(row_num, 0, prop.name,string_format)
         worksheet.write(row_num, 1, prop.postcode,string_format)
         worksheet.write(row_num, 2, prop.selling_price,price_format)
         worksheet.write(row_num, 3, 'yes' if prop.garden else 'NO',string_format )

        row_num +=1

        workbook.close()
        output.seek(0)

        file_name = 'Property Report.xlsx'

        return request.make_response(
            output.getvalue(),
            headers=[
                ('Content-Type', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'),
                ('Content-Disposition', f'attachment; filename={file_name}')
            ]
        )
from odoo import http


class TestApi(http.Controller):


    @http.route("/api/test", type="http", methods=["GET"],auth="none",csrf=False)
    def test_endpoint(self):
        print("inside test_endpoint")

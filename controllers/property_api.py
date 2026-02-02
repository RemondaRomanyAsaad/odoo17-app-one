import json
from odoo import http
from odoo.http import request


class PropertyAPI(http.Controller):

    @http.route("/v1/property", methods=["POST"], type="http", auth="none", csrf=False)
    def post_property(self):
        try:
            args = request.httprequest.data.decode()
            vals = json.loads(args)

            if not vals.get('name'):
                return request.make_json_response({
                    "message": "Name is required!",
                }, status=400)

            # استخدام sudo() ضروري لأن auth="none"
            res = request.env['property'].sudo().create(vals)

            if res:
                return request.make_json_response({
                    "message": "Property has been created successfully",
                    "id": res.id,
                    "name": res.name,
                }, status=201)

        except Exception as error:
            return request.make_json_response({
                "message": str(error),
            }, status=400)

# # @http.route("/v1/property/json", methods=["POST"], type="json", auth="none", csrf=False)
# # def post_property_json(self):
# #     args = request.httprequest.data.decode()
# #     vals = json.loads(args)
# #     res = request.env['property'].sudo().create(vals)
# #     if res:
# #         return [{
# #             "message": "Property has been created successfully"
# #         }]
#
# @http.route("/v1/property/<int:property_id>", methods=["PUT"], type="http", auth="none", csrf=False)
# def update_property(self, property_id):
#     try:
#         args = request.httprequest.data.decode()
#         vals = json.loads(args)
#
#         property_rec = request.env['property'].sudo().browse(property_id)
#
#         if not property_rec.exists():
#             return request.make_json_response({
#                 "message": f"Property with ID {property_id} not found",
#             }, status=404)
#
#         property_rec.write(vals)
#
#         return request.make_json_response({
#             "message": "Property has been updated successfully",
#             "id": property_rec.id,
#             "name": property_rec.name,
#         }, status=200)
#
#     except Exception as error:
#         return request.make_json_response({
#             "message": str(error),
#         }, status=400)
#
#
# @http.route(["/v1/property", "/v1/property/<int:property_id>"], methods=["GET"], type="http", auth="none", csrf=False)
# def get_property(self, property_id=None, **kwargs):
#     try:
#         if property_id:
#             res = request.env['property'].sudo().browse(property_id)
#
#             if not res.exists():
#                 return request.make_json_response({"message": "Property not found!"}, status=404)
#
#             return request.make_json_response({
#                 "id": res.id,
#                 "name": res.name,
#             }, status=200)
#
#         else:
#             properties = request.env['property'].sudo().search([])
#             data = [{"id": p.id, "name": p.name} for p in properties]
#             return request.make_json_response(data, status=200)
#
#     except Exception as error:
#         return request.make_json_response({"message": str(error)},
#                                           status=400)
#
#
# @http.route("/v1/property/<int:property_id>", methods=["DELETE"], type="http", auth="none", csrf=False)
# def delete_property(self, property_id, **kwargs):
#     try:
#         property_record = request.env['property'].sudo().browse(property_id)
#
#         if not property_record.exists():
#             return request.make_json_response({
#                 "message": "Property not found! It might have been deleted already."
#             }, status=404)
#
#         property_record.unlink()
#
#         return request.make_json_response({
#             "message": f"Property with ID {property_id} has been deleted successfully."
#         }, status=200)
#
#     except Exception as error:
#         return request.make_json_response({
#             "message": str(error)
#         }, status=400)

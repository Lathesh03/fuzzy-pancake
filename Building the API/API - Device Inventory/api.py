from flask import Flask, request, jsonify
from marshmallow import Schema, fields, ValidationError, validates_schema

app = Flask(__name__)

# Dictionary to mimic the database
devices = {
    "001": {"id": "001", "name": "Light bulb", "location": "hall", "status": "off"},
    "002": {"id": "002", "name": "Humidity sensor", "location": "bedroom", "status": "on"},
    "003": {"id": "003", "name": "Humidifier", "location": "bedroom", "status": "off"}
}


# Define Marshmallow Schema for request and response validation
class DeviceSchema(Schema):
    id = fields.Str(required=True)
    name = fields.Str(required=True)
    location = fields.Str(required=True)
    status = fields.Str(required=True)

    #Use validates_schema for custom validation logic
    @validates_schema(pass_original=True)
    def validate_required_fields(self, data, original_data, **kwargs):
        required_fields = ['id', 'name', 'location', 'status']
        # Check if the method is POST
        if request.method == 'POST':
            for field in required_fields:
                if field not in original_data:
                    raise ValidationError(f"Missing required field: {field}")
        # TODO: check if the method is POST, iterate over required fields, if any of them are absent in the provided data, raise ValidationError with a custom message indicating which filed is missing.


device_schema = DeviceSchema()

@app.route('/items/<string:identifier>', methods=['GET', 'PUT', 'DELETE'])
def device(identifier):
    if request.method == 'GET':
        device = devices.get(identifier)
        if not device:
            return jsonify({'message': 'Device not found'}), 404
        return jsonify(device), 200

    elif request.method == 'PUT':
        try:
            data = request.get_json() or {}
            args = device_schema.load(request.json, partial=True)
        except ValidationError as err:
            return jsonify(err.messages), 400

        if identifier not in devices:
            return jsonify({'message': 'Device not found'}), 404

        devices[identifier].update(args)
        return jsonify({"updated device": identifier}), 200

    elif request.method == 'DELETE':
        if identifier not in devices:
            return jsonify({'message': 'Device not found'}), 404
        del devices[identifier]
        return jsonify({'message': 'Device deleted'}), 200


@app.route('/items', methods=['GET', 'POST'])
def device_inventory():
    if request.method == 'GET':
        # Return the list of devices wrapped in 'items'
        return jsonify({'items': devices}), 200

    elif request.method == 'POST':
        try:
            # CRITICAL FIX: Use get_json() to avoid 'None' crash
            data = request.get_json()
            if data is None:
                return jsonify({'message': 'No input data provided'}), 400

            new_device = device_schema.load(data)
        except ValidationError as err:
            return jsonify(err.messages), 400

        # Check if the new device id is already present in our data
        if new_device['id'] in devices:
            return jsonify({'message': f"Device with id {new_device['id']} already exists"}), 400

        # Add a new device to devices
        devices[new_device['id']] = new_device
        return jsonify({"Posted a device": new_device}), 201






if __name__ == "__main__":
    app.run("0.0.0.0", port=5000, debug=True)

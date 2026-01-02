from flask import Flask, request, jsonify
from marshmallow import Schema, fields, ValidationError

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
    location = fields.Str(required=True) # Changed Location -> location to match DB
    status = fields.Str(required=True)


device_schema = DeviceSchema()


@app.route('/items/<string:identifier>', methods=['GET', 'PUT', 'DELETE'])
def device(identifier):
    if request.method == 'GET':
        device_data = devices.get(identifier)

        # 2. Check if the data exists
        if not device_data:
            return jsonify({'message': 'Device not found'}), 404

        # 3. Return the DATA, not the function
        return jsonify(device_data), 200

    elif request.method == 'PUT':
        try:
            args = device_schema.load(request.json, partial=True)
        except ValidationError as err:
            return jsonify(err.messages), 400

        # TODO: if there's no such identifier in our data,  return a device not found message and a 404 response code
        if identifier not in devices:
            return jsonify({'message': 'Device not found'}), 404

        devices[identifier].update(args)
        return jsonify({"updated device": identifier}), 200

    elif request.method == 'DELETE':
        # TODO: if there's no such identifier in our data, return the device not found message and a 404 response code
        # TODO: delete the device with the identifier provided, return a device deleted message and a response code 200
        if identifier not in devices:
            return jsonify({'message': 'Device not found'}), 404

        del devices[identifier]
        return jsonify({'message': 'Device deleted'}), 200

if __name__ == "__main__":
    app.run("0.0.0.0", port=5000, debug=True)

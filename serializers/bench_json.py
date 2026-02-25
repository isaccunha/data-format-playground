import json

def serializer(data):
    """Converts a dictionary to a minified, UTF-8 encoded JSON byte string."""
    return json.dumps(data, separators=(',', ':')).encode('utf-8')

def deserializer(payload):
    """Parses a UTF-8 encoded JSON byte payload back into a Python dictionary."""
    data = json.loads(payload)
    return data

# Maps each dataset profile to its specific (serializer, deserializer) tuple
FUNCTIONS = {
    "dense": (serializer, deserializer),
    "sparse": (serializer, deserializer),
    "mixed": (serializer, deserializer)
}
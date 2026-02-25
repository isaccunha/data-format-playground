import cbor2

def serializer(data):
    """Converts a Python dictionary or list into a  CBOR binary payload."""
    return cbor2.dumps(data)

def deserializer(payload):
    """Parses a CBOR binary payload back into a standard Python data structure."""
    data = cbor2.loads(payload)
    return data

# Maps each dataset profile to its specific (serializer, deserializer) tuple
FUNCTIONS = {
    "dense": (serializer, deserializer),
    "sparse": (serializer, deserializer),
    "mixed": (serializer, deserializer)
}
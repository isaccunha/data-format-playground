import msgpack

def serializer(data):
    """Converts a Python dictionary or list into a MessagePack binary payload."""
    return msgpack.packb(data)

def deserializer(payload):
    """Parses a MessagePack binary payload back into a standard Python data structure."""
    data = msgpack.unpackb(payload)
    return data

# Maps each dataset profile to its specific (serializer, deserializer) tuple
FUNCTIONS = {
    "dense": (serializer, deserializer),
    "sparse": (serializer, deserializer),
    "mixed": (serializer, deserializer)
}
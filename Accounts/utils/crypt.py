# def makeKey(value):
#     import hashlib
#     import base64

#     staticKey = value
#     hashed_bytes = hashlib.sha256(staticKey.encode()).digest()
#     final_bytes = hashed_bytes[:32]
#     key = base64.urlsafe_b64encode(final_bytes)
#     return key.decode()

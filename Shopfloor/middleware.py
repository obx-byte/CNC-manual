"""Middleware for adding a CSP nonce to each request and response."""

import base64
import os


def csp_nonce_middleware(get_response):
    """Add a CSP nonce to each request and response."""

    def middleware(request):
        """Attach a nonce to the request and add a CSP header to the response."""
        nonce = base64.b64encode(os.urandom(16)).decode()
        request.csp_nonce = nonce  # attach to request

        response = get_response(request)
        # Add CSP header with nonce
        response["Content-Security-Policy"] = f"script-src 'self' 'nonce-{nonce}';"
        return response

    return middleware

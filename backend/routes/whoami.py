import ipaddress
import os

from fastapi import APIRouter, Request

from backend.schemas import ok

router = APIRouter(tags=['Network'])


def classify(client_ip, server_ip):
    """LOCAL if the client is loopback or the server's own IP, otherwise REMOTE."""
    try:
        if ipaddress.ip_address(client_ip).is_loopback:
            return 'LOCAL'
    except ValueError:
        pass
    return 'LOCAL' if client_ip == server_ip else 'REMOTE'


@router.get('/api/v1/whoami')
def whoami(request: Request):
    # request.client is the real TCP peer. Forwarding headers are ignored on purpose.
    client_ip = request.client.host if request.client else 'unknown'
    server_ip = os.getenv('SERVER_IP', '127.0.0.1')
    return ok(dict(client_ip=client_ip, server_ip=server_ip, connection=classify(client_ip, server_ip)))

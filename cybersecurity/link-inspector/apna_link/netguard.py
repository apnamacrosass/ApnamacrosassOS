"""Address filtering, so the inspector can never be used to reach internal networks (SSRF)."""

import ipaddress
import socket

ALLOWED_PORTS = {80, 443, 8080, 8443}
_NAT64 = ipaddress.ip_network("64:ff9b::/96")


class BlockedAddress(Exception):
    """The destination is not a public internet address."""


def is_public(address: str) -> bool:
    ip = ipaddress.ip_address(address.split("%")[0])
    if isinstance(ip, ipaddress.IPv6Address):
        embedded = ip.ipv4_mapped or ip.sixtofour
        if embedded is None and ip in _NAT64:
            embedded = ipaddress.IPv4Address(int(ip) & 0xFFFFFFFF)
        if embedded is not None:
            return is_public(str(embedded))
        if ip.teredo is not None:
            return False
    return ip.is_global and not (ip.is_multicast or ip.is_reserved or ip.is_unspecified)


def system_resolver(host: str, port: int) -> list[str]:
    infos = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    return list(dict.fromkeys(str(info[4][0]) for info in infos))


def resolve_public(host: str, port: int, resolver=system_resolver) -> str:
    """Resolve a host and return one address to connect to.

    Every returned address must be public. The caller connects to exactly this address, so a
    second DNS answer cannot redirect the request (DNS rebinding).
    """
    if port not in ALLOWED_PORTS:
        raise BlockedAddress(f"port {port} is not allowed")
    addresses = resolver(host, port)
    if not addresses:
        raise OSError("no address found")
    if not all(is_public(a) for a in addresses):
        raise BlockedAddress("the address is private, local or reserved")
    return addresses[0]

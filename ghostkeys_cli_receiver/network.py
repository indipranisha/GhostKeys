"""IP-only connection metadata and common status labels."""
import ipaddress
import socket

def resolve_address(value,family='IPv4'):
    value=str(value).strip().strip('[]')
    expected=socket.AF_INET6 if family=='IPv6' else socket.AF_INET
    try:
        address=ipaddress.ip_address(value)
        if address.version != (6 if family=='IPv6' else 4):raise ValueError('Address does not match selected IP version')
        return str(address)
    except ValueError:
        try:return socket.getaddrinfo(value,None,expected,socket.SOCK_STREAM)[0][4][0]
        except OSError as error:raise ValueError(f'Enter a reachable {family} address or resolvable hostname') from error

def display_ip(value):
    try:return str(ipaddress.ip_address(str(value)))
    except ValueError:return '—'

def pairing_ipv4(value):
    """The v1 QR format is IPv4-only; never encode a placeholder or IPv6."""
    try:
        address=ipaddress.ip_address(str(value).strip())
        if address.version!=4 or address in ipaddress.ip_network("192.0.0.0/24") or address.is_loopback or address.is_link_local or address.is_unspecified or address.is_multicast:
            raise ValueError()
        return str(address)
    except ValueError:
        raise ValueError('No usable IPv4 address for QR pairing. Connect to an IPv4 LAN or set QR pairing IPv4 in Receiver settings. IPv6 QR pairing is not supported.') from None

def machine_info():
    addresses=[]
    try:addresses.extend(item[4][0] for item in socket.getaddrinfo(socket.gethostname(),None))
    except OSError:pass
    # UDP connect chooses a route without sending a packet or needing Internet access.
    try:
        with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as route:
            route.connect(('192.0.2.1',9));addresses.append(route.getsockname()[0])
    except OSError:pass
    usable=[]
    for value in addresses:
        try:
            address=ipaddress.ip_address(value.split('%')[0])
            if address.version==4 and address in ipaddress.ip_network('192.0.0.0/24'):continue
            if not (address.is_loopback or address.is_link_local or address.is_unspecified or address.is_multicast):usable.append(address)
        except ValueError:pass
    usable.sort(key=lambda address:address.version)
    return {'ip':str(usable[0]) if usable else '—'}

def details(sender_ip,receiver_ip,local_port,receiver_port,ssh_port=None):
    text=f'Sender IP: {display_ip(sender_ip)}  ·  Receiver IP: {display_ip(receiver_ip)}\nLocal Port: {local_port}  ·  Receiver Port: {receiver_port}'
    if ssh_port is not None:text+=f'  ·  SSH Port: {ssh_port}'
    return text

def transfer_details(stats,speed=0,rates=None):
    rates=rates or {'bytes':max(0,speed),'characters':0,'words':0}
    return (f'Transferred: {stats["words"]:,} words · {stats["characters"]:,} characters · {stats["bytes"]:,} bytes'
            f'\n{max(0,rates["bytes"]):.0f} B/s · {max(0,rates["characters"]):.1f} char/s · {max(0,rates["words"]):.1f} words/s'
            f' · {max(0,rates["characters"])*60:.0f} char/min · {max(0,rates["words"])*60:.0f} words/min')

def local_address(receiver_ip):
    try:
        family=socket.AF_INET6 if ipaddress.ip_address(receiver_ip).version==6 else socket.AF_INET
        with socket.socket(family,socket.SOCK_DGRAM) as route:
            route.connect((receiver_ip,22));return route.getsockname()[0]
    except (OSError,ValueError):return '—'

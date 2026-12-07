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

def machine_info():
    try:
        addresses=[item[4][0] for item in socket.getaddrinfo(socket.gethostname(),None)]
        usable=[ipaddress.ip_address(value.split('%')[0]) for value in addresses]
        usable=[value for value in usable if not value.is_loopback and not value.is_link_local]
        return {'ip':str(sorted(usable,key=lambda address:address.version)[0]) if usable else '—'}
    except (OSError,ValueError):return {'ip':'—'}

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

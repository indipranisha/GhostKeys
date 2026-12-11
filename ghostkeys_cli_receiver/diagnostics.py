import re
ERRORS = {
 'GK-NET-1001': ('Connection unreachable','Check the receiver address, Wi-Fi, VPN local-network rules and SSH port. Test SSH separately before changing credentials.'),
 'GK-AUTH-1002': ('SSH authentication failed','Verify the SSH username and password or key for this destination. Do not share secrets in screenshots.'),
 'GK-NET-1003': ('Forwarding refused','Start the receiver on its configured port. The SSH service must allow forwarding to that loopback port. Do not enable unrestricted forwarding.'),
 'GK-PORT-1004': ('Local port occupied','Stop the other sender or select an unused Local Port. The Receiver Port is a separate destination setting.'),
 'GK-TOKEN-1005': ('Receiver token rejected','Copy the current receiver token privately, save the sender settings, and reconnect. Refreshing a token invalidates old clients.'),
 'GK-FOCUS-1006': ('Typing destination unavailable','Select a disposable editable field. Grant the platform typing permission and check focus before resuming.'),
 'GK-BATCH-1007': ('Uncertain typing acknowledgement','Stop and compare the destination with the acknowledged highlight. Never automatically resend an uncertain batch.'),
 'GK-UPDATE-1008': ('Update blocked','Disconnect and stop typing. Preserve local edits and verify the checkout role. Never discard local changes to force an update.'),
 'GK-STORE-1009': ('Protected storage unavailable','Unlock the OS credential store or install its supported backend. GhostKeys will not save secrets as plaintext.'),
 'GK-INPUT-1010': ('Invalid settings','Use a reachable receiver host. Check whole-number limits: WPM 1–800, batch 2–128, ports 1–65535. Saved preferences are not replaced until Save.'),
 'GK-PROFILE-1011': ('Connection profile unavailable','Use a unique alias. Unlock protected storage, then retry. Removing a profile removes its saved secrets, not an operating-system account.'),
 'GK-SESSION-1012': ('Typing session already active','Stop or disconnect the sender before starting another send. Do not create a second session or replay text.'),
 'GK-SESSION-1013': ('Typing session ended','Stop and inspect the last acknowledged text. Reconnect, reselect the target and arm before explicitly starting a new session.'),
 'GK-INTERNAL-1099': ('Unexpected application error','Stop typing, copy the redacted diagnostic code, and report the platform and reproduction steps. Do not include tokens or text to send.')
}
ERRORS['GK-SSH-2003']=('SSH host identity not verified','Independently verify the server fingerprint; never accept an unknown/changed key blindly.')
ERRORS['GK-CLI-2001']=('Clipboard unavailable','Use UTF-8 files or stdin, or install/configure the OS clipboard helper.')
ERRORS['GK-CLI-2002']=('Native input backend unavailable','Run in a supported interactive desktop session; Linux Receiver currently requires X11 and xdotool.')

def error_code(message):
    matched=re.search(r'GK-[A-Z]+-\d{4}',str(message))
    if matched and matched.group() in ERRORS:return matched.group()
    s=str(message).lower()
    rules=[('GK-SSH-2003',('host key','fingerprint','hostkey')),
           ('GK-PROFILE-1011',('unknown profile','alias already','profile unavailable','at most 50')),
           ('GK-STORE-1009',('chmod','protected storage','config directory')),
           ('GK-CLI-2001',('clipboard','pyperclip')),
           ('GK-CLI-2002',('wayland','x11','xdotool','unsupported os')),
           ('GK-SESSION-1012',('already active','another sender','unfinished batch')),
           ('GK-SESSION-1013',('session ended','sender expired','session expired')),
           ('GK-PORT-1004',('address already in use','errno 48','errno 98')),
           ('GK-NET-1003',('forwarding','administratively prohibited','open channel')),
           ('GK-AUTH-1002',('authentication','bad password','permission denied')),
           ('GK-TOKEN-1005',('token','unauthorized')),
           ('GK-FOCUS-1006',('focus','accessibility','editable field')),
           ('GK-BATCH-1007',('ambiguous','acknowledgement','acknowledgment')),
           ('GK-UPDATE-1008',('checkout','local changes','update blocked')),
           ('GK-STORE-1009',('keyring','credential store','keychain')),
           ('GK-NET-1001',('timed out','timeout','no route','connection refused','unreachable','connection lost')),
           ('GK-INPUT-1010',('must be','invalid','whole number','required','ipv4'))]
    return next((code for code,words in rules if any(w in s for w in words)),'GK-INTERNAL-1099')

def diagnostic(message,code=None):
    code=code or error_code(message)
    title,action=ERRORS.get(code,ERRORS['GK-INTERNAL-1099'])
    # A diagnostic deliberately excludes the original exception, which may contain
    # a token, endpoint, clipboard content or third-party response body.
    return f'{code} · {title}. {action}'

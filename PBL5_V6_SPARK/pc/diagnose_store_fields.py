"""Read-only Firestore store-field diagnosis. Never prints passwords or tokens."""
from pathlib import Path
import sys



def password_details(value):
    """Return only format metadata; never return password contents."""
    if not isinstance(value, str):
        return ['PASSWORD_REASON: can kieu string.']
    n = len(value)
    lines = [
        'PASSWORD_LENGTH: ' + str(n),
        'LEADING_SPACES: ' + str(n - len(value.lstrip(' '))),
        'TRAILING_SPACES: ' + str(n - len(value.rstrip(' '))),
    ]
    bad = [i + 1 for i, c in enumerate(value) if ord(c) < 32 or ord(c) > 126]
    lines.append('NON_ASCII_OR_CONTROL_POSITIONS: ' + (','.join(map(str, bad)) if bad else 'none'))
    if n == 0:
        lines.append('PASSWORD_REASON: chuoi rong, chi hop le voi mang Wi-Fi mo.')
    elif n == 64:
        if all(c in '0123456789abcdefABCDEF' for c in value):
            lines.append('PASSWORD_REASON: 64 ky tu hex, hop le ve dinh dang.')
        else:
            lines.append('PASSWORD_REASON: 64 ky tu thi phai la HEX; chuoi nay khong phai HEX.')
    elif not 8 <= n <= 63:
        lines.append('PASSWORD_REASON: mat khau thong thuong phai dai 8-63 ky tu.')
    elif bad:
        lines.append('PASSWORD_REASON: co ky tu an/dieu khien hoac ngoai ASCII tai vi tri neu tren.')
    else:
        lines.append('PASSWORD_REASON: hop le ve dinh dang; dau cach thong thuong duoc chap nhan.')
    lines.append('Chu y: dinh dang hop le chua chung minh mat khau khop router.')
    return lines


def main():
    candidates = [Path(__file__).resolve().parent,
                  Path(__file__).resolve().parent / 'pc', Path.cwd() / 'pc']
    pc = next((p for p in candidates if (p / 'spark_backend.py').is_file()), None)
    if pc is None:
        print('Luu file nay vao thu muc pc cua PBL5_V6_SPARK roi chay lai.')
        return 1
    sys.path.insert(0, str(pc))
    from spark_backend import SparkBackend, SparkConfig
    from backend import BackendError
    from protocol import valid_text, valid_wifi

    try:
        backend = SparkBackend(SparkConfig.load(pc / 'spark_config.json'))
    except BackendError as error:
        print('CONFIG_ERROR:', error.code)
        return 1

    def check(field, value, valid):
        state = 'OK' if valid else 'SAI'
        kind = 'thieu/null' if value is None else type(value).__name__
        print('  ' + field + ': ' + state + ' (kieu ' + kind + ')')
        return bool(valid)

    print('STORE_FIELDS_DIAGNOSTIC_V2')
    failures = 0
    for label, uid in [('STORE01', 'C79A0C03'), ('STORE02', 'F0780E04'),
                       ('STORE03', 'CD4B1E03')]:
        print('\n' + label + ' | RFID=' + uid)
        try:
            backend._begin()
            backend._check_device()
            mapping = backend._get(['rfidStores', uid])
            sid = mapping.get('storeId')
            if not valid_text(sid, 255) or '/' in sid or sid in ('.', '..'):
                check('rfidStores.storeId', sid, False)
                failures += 1
                continue
            print('  store_id=' + sid)
            data = backend._get(['stores', sid])
            results = [
                check('storeName', data.get('storeName'), valid_text(data.get('storeName'), 255)),
                check('ownerUid', data.get('ownerUid'), valid_text(data.get('ownerUid'), 128)),
                check('rfidId', data.get('rfidId'), data.get('rfidId') == uid),
                check('wifiSSID', data.get('wifiSSID'), valid_text(data.get('wifiSSID'), 32)),
                check('wifiPassword', data.get('wifiPassword'), valid_wifi('diagnostic', data.get('wifiPassword'))),
                check('enabled (co the khong co)', data.get('enabled'), data.get('enabled') is not False),
            ]
            for detail in password_details(data.get('wifiPassword')):
                print('  ' + detail)
            if all(results):
                print('  STORE_FIELDS_OK: cac truong dap ung kiem tra dinh dang.')
            else:
                failures += 1
                print('  Hay sua cac truong SAI trong document cua hang nay.')
        except BackendError as error:
            failures += 1
            print('  READ_ERROR:', error.code, 'HTTP=' + str(error.status))
        except Exception as error:
            failures += 1
            print('  DIAGNOSTIC_ERROR:', type(error).__name__)
    print('\nChi doc Firestore. Khong thay doi du lieu. Khong in mat khau/token.')
    print('Kiem tra nay KHONG thu ket noi Wi-Fi that cua ESP32.')
    return 1 if failures else 0


if __name__ == '__main__':
    raise SystemExit(main())

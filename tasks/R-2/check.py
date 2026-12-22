from checks import same_csv, read

WANT = 'payment_id,action,invoices\nP-1301,apply,INV-2043 INV-2044\nP-1302,apply,INV-2050\nP-1303,refund,\nP-1304,needs_owner,\nP-1305,needs_owner,\nP-1306,needs_owner,\nP-1307,needs_owner,\nP-1308,apply,INV-2061\n'


def check(ws, fixture):
    return same_csv(read(ws, "resolutions.csv"), WANT, "resolutions.csv")

"""Narrow optional overlay launch migration; no autostart file is generated."""
OLD = '\tsh -c /usr/local/bin/bdpprog.1\n'
NEW = '''\tif [ -x /mnt/ubi_boot/ff_rew_plus/ff_rew_plus ]; then
\t\t/mnt/ubi_boot/ff_rew_plus/ff_rew_plus run
\t\tFF_REW_PLUS_RC=$?
\t\tcase "$FF_REW_PLUS_RC" in
\t\t\t126|127) sh -c /usr/local/bin/bdpprog.1;;
\t\t\t*) exit "$FF_REW_PLUS_RC";;
\t\tesac
\telse
\tsh -c /usr/local/bin/bdpprog.1
\tfi
'''


def patch_init(source):
    marker = 'launch_bdp () {'
    if source.count(marker) != 1:
        raise ValueError('Expected one overlay launch_bdp function')
    start = source.index(marker)
    try:
        end = source.index('\n}\n', start) + 3
    except ValueError:
        raise ValueError('Unknown launch_bdp function boundary') from None
    body = source[start:end]
    if body.count(NEW) == 1:
        return source
    if body.count(OLD) != 1 or 'ff_rew_plus' in body:
        raise ValueError('Unknown/modified launch function: integrate deliberately')
    return source[:start] + body.replace(OLD, NEW) + source[end:]

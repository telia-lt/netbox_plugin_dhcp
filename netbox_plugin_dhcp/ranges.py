from ipaddress import ip_interface


def group_addresses(addresses):
    hosts = sorted({ip_interface(str(address)).ip for address in addresses})
    ranges = []
    for host in hosts:
        if ranges and host.version == ranges[-1][1].version and int(host) == int(ranges[-1][1]) + 1:
            ranges[-1] = (ranges[-1][0], host)
        else:
            ranges.append((host, host))
    return ranges

from django.contrib.contenttypes.models import ContentType

from dcim.models import Device, Interface
from ipam.choices import IPAddressStatusChoices
from ipam.models import IPAddress, Prefix
from netbox.views.generic import ObjectView
from utilities.views import ViewTab, register_model_view

from .ranges import group_addresses


@register_model_view(Device, name="dhcp_ranges", path="dhcp-ranges")
class DeviceDHCPView(ObjectView):
    queryset = Device.objects.all()
    template_name = "netbox_plugin_dhcp/device_dhcp.html"
    additional_permissions = [
        "dcim.view_interface",
        "ipam.view_ipaddress",
        "ipam.view_prefix",
    ]
    tab = ViewTab(label="DHCP rėžiai", permission="ipam.view_ipaddress")

    def get_extra_context(self, request, instance):
        interfaces = Interface.objects.restrict(request.user, "view").filter(
            device=instance
        ).order_by("name", "pk")
        interfaces_by_id = {interface.pk: interface for interface in interfaces}
        addresses = IPAddress.objects.restrict(request.user, "view").filter(
            assigned_object_type=ContentType.objects.get_for_model(Interface),
            assigned_object_id__in=interfaces_by_id,
        ).select_related("vrf").order_by("assigned_object_id", "address", "pk")

        networks = {}
        rows = []
        for address in addresses:
            network = str(address.address.cidr)
            key = (network, address.vrf_id)
            if key not in networks:
                prefixes = list(
                    Prefix.objects.restrict(request.user, "view").filter(
                        prefix=network, vrf_id=address.vrf_id
                    ).order_by("pk")
                )
                ranges = []
                if prefixes:
                    dhcp_addresses = IPAddress.objects.restrict(
                        request.user, "view"
                    ).filter(
                        vrf_id=address.vrf_id,
                        status=IPAddressStatusChoices.STATUS_DHCP,
                        address__net_host_contained=network,
                    ).values_list("address", flat=True)
                    ranges = group_addresses(dhcp_addresses)
                networks[key] = (prefixes, ranges)

            prefixes, ranges = networks[key]
            rows.append({
                "interface": interfaces_by_id[address.assigned_object_id],
                "address": address,
                "network": network,
                "prefixes": prefixes,
                "ranges": ranges,
            })

        return {"rows": rows}

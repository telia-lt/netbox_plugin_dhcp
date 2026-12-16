from django.test import TestCase
from django.urls import reverse

from dcim.models import Interface
from ipam.models import IPAddress, Prefix, VRF
from users.models import User
from utilities.testing import create_test_device

from netbox_plugin_dhcp.ranges import group_addresses


class GroupAddressesTest(TestCase):
    def test_group_consecutive_unique_hosts(self):
        ranges = group_addresses([
            "192.0.2.12/32", "192.0.2.10/24", "192.0.2.11/32",
            "192.0.2.10/32", "192.0.2.20/24",
        ])
        self.assertEqual(
            [(str(start), str(end)) for start, end in ranges],
            [("192.0.2.10", "192.0.2.12"), ("192.0.2.20", "192.0.2.20")],
        )

    def test_ipv6_and_empty(self):
        self.assertEqual(group_addresses([]), [])
        ranges = group_addresses(["2001:db8::2/128", "2001:db8::1/64"])
        self.assertEqual([(str(a), str(b)) for a, b in ranges], [("2001:db8::1", "2001:db8::2")])


class DeviceDHCPViewTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_superuser(username="admin", password="test")
        cls.device = create_test_device("router")
        interface = Interface.objects.create(device=cls.device, name="VLAN19", type="virtual")
        cls.vrf = VRF.objects.create(name="VRF A", rd="65000:1")
        Prefix.objects.create(prefix="192.0.2.0/24", vrf=cls.vrf)
        IPAddress.objects.create(address="192.0.2.1/24", vrf=cls.vrf, assigned_object=interface)
        IPAddress.objects.create(address="192.0.2.10/32", vrf=cls.vrf, status="dhcp")
        IPAddress.objects.create(address="192.0.2.11/24", vrf=cls.vrf, status="dhcp")
        IPAddress.objects.create(address="192.0.2.13/24", vrf=cls.vrf, status="dhcp")
        IPAddress.objects.create(address="192.0.2.12/24", vrf=cls.vrf, status="active")
        IPAddress.objects.create(address="192.0.2.99/24", status="dhcp")

    def test_tab_displays_only_matching_dhcp_addresses(self):
        self.client.force_login(self.user)
        device_response = self.client.get(self.device.get_absolute_url())
        self.assertContains(device_response, "DHCP rėžiai")
        self.assertContains(device_response, reverse("dcim:device_dhcp_ranges", kwargs={"pk": self.device.pk}))
        response = self.client.get(reverse("dcim:device_dhcp_ranges", kwargs={"pk": self.device.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "192.0.2.10")
        self.assertContains(response, "192.0.2.11")
        self.assertContains(response, "192.0.2.13")
        self.assertNotContains(response, "192.0.2.12")
        self.assertNotContains(response, "192.0.2.99")
        self.assertEqual(len(response.context["rows"][0]["ranges"]), 2)

    def test_missing_exact_prefix_does_not_infer_a_pool(self):
        Prefix.objects.filter(vrf=self.vrf).delete()
        Prefix.objects.create(prefix="192.0.0.0/16", vrf=self.vrf)
        self.client.force_login(self.user)
        response = self.client.get(reverse("dcim:device_dhcp_ranges", kwargs={"pk": self.device.pk}))
        self.assertContains(response, "Nenustatyta")
        self.assertNotContains(response, "192.0.2.10")

    def test_user_without_permissions_cannot_access_tab(self):
        user = User.objects.create_user(username="no-access", password="test")
        self.client.force_login(user)
        response = self.client.get(reverse("dcim:device_dhcp_ranges", kwargs={"pk": self.device.pk}))
        self.assertEqual(response.status_code, 403)

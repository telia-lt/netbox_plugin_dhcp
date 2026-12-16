from netbox.plugins import PluginConfig


class DeviceDHCPConfig(PluginConfig):
    name = "netbox_plugin_dhcp"
    verbose_name = "Device DHCP"
    description = "Display DHCP address ranges for device interface networks"
    version = "0.1.0"
    min_version = "4.4.6"
    max_version = "4.4.6"


config = DeviceDHCPConfig

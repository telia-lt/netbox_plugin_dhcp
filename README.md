# NetBox Plugin DHCP

NetBox 4.4.6 papildinys įrenginio puslapyje prideda skirtuką **DHCP rėžiai**. Jis
neredaguoja duomenų ir nesijungia prie DHCP serverio.

Kiekvienam prieinamos sąsajos IP adresui ieškomas tiksliai jo tinklą ir VRF
atitinkantis NetBox `Prefix`. Jame esantys to paties VRF IP adresai, kurių
būsena yra `DHCP`, sugrupuojami į gretimų adresų rėžius. Taikomos naudotojo
objektų peržiūros teisės, todėl rezultatai gali būti nepilni. Rėžiai atspindi
NetBox įrašus, o ne būtinai tikrąją DHCP serverio konfigūraciją. Nepalaikomi
`IP Range` objektai. Jei tikslaus Prefix nėra arba jis neprieinamas, rėžis
nenustatomas. Palaikomi IPv4 ir IPv6.

## Diegimas su NetBox Docker

Papildinys turi būti įdiegtas į visus NetBox konteinerius naudojančius tą
patį kodą, įskaitant worker ir housekeeping. Pavyzdys, kai šio projekto
aplankas nukopijuotas į NetBox Docker projekto `netbox_plugin_dhcp` aplanką:

1. Sukurkite savo Docker atvaizdą, paremtą tuo pačiu 4.4.6 NetBox atvaizdu,
   kurį naudojate dabar. Pavyzdinis Dockerfile:

   ```dockerfile
   FROM netboxcommunity/netbox:v4.4.6-3.4.2
   COPY netbox_plugin_dhcp /opt/netbox-plugin-dhcp
   RUN uv pip install --python /opt/netbox/venv/bin/python --no-cache /opt/netbox-plugin-dhcp
   ```

   Iš NetBox Docker projekto katalogo sukurkite atvaizdą, pvz.,
   `docker build -t netbox-dhcp:4.4.6 -f Dockerfile-Plugins .`.

2. Nurodykite sukurtą atvaizdą NetBox ir worker paslaugoms bei housekeeping
   paslaugai, jei ji naudojama. Pavyzdys `docker-compose.override.yml`
   faile, išsaugant esamus šio failo nustatymus:

   ```yaml
   services:
     netbox:
       image: netbox-dhcp:4.4.6
     netbox-worker:
       image: netbox-dhcp:4.4.6
   ```

   Įtraukite papildinį į esamą `configuration/plugins.py` sąrašą (kitų
   papildinių neištrinkite):

   ```python
   PLUGINS = [
       "netbox_plugin_dhcp",
   ]
   ```

3. Paleiskite `docker compose up -d` pagal savo Docker Compose konfigūraciją.
   Papildinys neturi modelių ar migracijų.

Naudotojams būtinos `dcim.view_device`, `dcim.view_interface`,
`ipam.view_prefix` ir `ipam.view_ipaddress` peržiūros teisės.

## Testavimas

NetBox aplinkoje, įjungus papildinį ir turint veikiantį testinį PostgreSQL:

```shell
cd /opt/netbox/netbox
../venv/bin/python manage.py test netbox_plugin_dhcp.tests
```

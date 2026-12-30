"""Offline consistency checks for the IOS text files. No simulator dependency."""
from pathlib import Path
from ipaddress import ip_address, ip_network
import unittest

ROOT = Path(__file__).resolve().parent
def config(name):
    return (ROOT / (name + '.txt')).read_text().splitlines()

router, core, access = map(config, ['R-CAMPUS','SW-CORE','SW-ACCESS'])
def block(cfg, header):
    start = cfg.index(header) + 1
    return cfg[start:cfg.index('exit',start)]

def forwarded(src, dst):
    commands = block(router, f'interface GigabitEthernet0/0.{src}')
    acls = [line.split()[2] for line in commands if line.startswith('ip access-group ') and line.endswith(' in')]
    if not acls:
        return True
    for line in router:
        if not line.startswith('access-list ' + acls[0] + ' '):
            continue
        _, _, action, proto, source, target = line.split(' ',5)
        assert proto == 'ip' and source == 'any'
        if target == 'any' or ip_address(dst) in ip_network(target.replace(' ', '/')):
            return action == 'permit'
    return False

class NetworkPlan(unittest.TestCase):
    def test_gateways(self):
        networks=[]
        for v in (10,20,30,40,50):
            sub = block(router,f'interface GigabitEthernet0/0.{v}')
            self.assertIn(f'encapsulation dot1Q {v}',sub)
            self.assertIn(f'ip address 10.10.{v}.1 255.255.255.0',sub)
            net=ip_network(f'10.10.{v}.0/24')
            self.assertFalse(any(net.overlaps(other) for other in networks))
            networks.append(net)
        self.assertIn('no shutdown',block(router,'interface GigabitEthernet0/0'))

    def test_dhcp_options(self):
        self.assertEqual(4,len([x for x in router if x.startswith('ip dhcp pool ')]))
        for v,name in [(10,'ADMIN'),(20,'FACULTY'),(30,'STUDENT'),(40,'LIBRARY')]:
            pool = block(router,'ip dhcp pool '+name)
            self.assertIn(f'network 10.10.{v}.0 255.255.255.0',pool)
            self.assertIn(f'default-router 10.10.{v}.1',pool)
            self.assertIn('dns-server 10.10.50.10',pool)
            self.assertIn(f'ip dhcp excluded-address 10.10.{v}.1 10.10.{v}.20',router)
            self.assertTrue(forwarded(v,'255.255.255.255'))

    def test_access_ports(self):
        for sw,port,v in [(core,2,10),(core,3,20),(core,4,50),(access,2,30),(access,3,40),(access,4,30)]:
            b = block(sw,f'interface Fa0/{port}')
            self.assertIn('switchport mode access',b)
            self.assertIn(f'switchport access vlan {v}',b)
            self.assertIn(f'vlan {v}',sw)
            self.assertIn('no shutdown',b)

    def test_trunks(self):
        for sw,port,tags in [(core,1,'10,20,30,40,50'),(core,5,'30,40'),(access,1,'30,40')]:
            b=block(sw,f'interface Fa0/{port}')
            self.assertIn('switchport mode trunk',b)
            self.assertIn('switchport trunk allowed vlan '+tags,b)
            for tag in tags.split(','):
                self.assertIn('vlan '+tag,sw)

    def test_traffic_matrix(self):
        denied = {(30,10),(40,10),(40,20)}
        for src in (10,20,30,40,50):
            for dst in (10,20,30,40,50):
                if src == dst:
                    continue
                host = 10 if dst == 50 else 21
                self.assertEqual(forwarded(src, f'10.10.{dst}.{host}'), (src,dst) not in denied,(src,dst))

    def test_portal(self):
        page = (ROOT/'index.html').read_text()
        self.assertIn('portal.campus.test',page)
        self.assertIn('Library',page)
        self.assertTrue(page.strip().endswith('</html>'))

if __name__ == '__main__':
    unittest.main(verbosity=2)

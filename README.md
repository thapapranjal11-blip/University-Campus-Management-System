# University Campus Management System

A Cisco Packet Tracer networking project for a small university campus. Students can read notices over Ethernet or Wi-Fi, but cannot reach the administration network. A faculty PC can reach the same admin PC, which makes a useful control test during a demonstration.

**[University-Campus.pkt](University-Campus.pkt)** | [Project guide](Campus-Network-Guide.pdf) · [Two-page report](Campus-Two-Page-Report.pdf)

![Campus network showing the router, two switches and five VLANs](Topology.png)

## What the network does

- One Cisco 2911 routes between five 802.1Q VLANs using subinterfaces on G0/0.
- Two 2960 switches separate office, student, library and server traffic.
- Four DHCP pools assign client addresses. Each subnet reserves .1 through .20.
- The DNS and HTTP server at `10.10.50.10` hosts `http://portal.campus.test` inside the lab.
- An access point bridges the tablet into the student VLAN. The portal contains sample notices, with no real student records.

| VLAN | Group | Subnet | Gateway | Access rule on traffic from this group |
| --- | --- | --- | --- | --- |
| 10 | Administration | 10.10.10.0/24 | 10.10.10.1 | No inbound filter |
| 20 | Faculty | 10.10.20.0/24 | 10.10.20.1 | No inbound filter |
| 30 | Students and Wi-Fi | 10.10.30.0/24 | 10.10.30.1 | ACL 110 blocks administration |
| 40 | Library | 10.10.40.0/24 | 10.10.40.1 | ACL 120 blocks administration and faculty |
| 50 | DNS and HTTP | 10.10.50.0/24 | 10.10.50.1 | Fixed server address |

## Run the saved simulation

Download [University-Campus.pkt](University-Campus.pkt) and open it in Cisco Packet Tracer 9.0.1. Wait for the switch links to turn green or click Fast Forward Time. Select **Student > Desktop > Web Browser**, enter `http://portal.campus.test` and click **Go**. This hostname only works inside the simulated campus.

### Live results

| Test | Result |
| --- | --- |
| DHCP on R-CAMPUS | Five automatic leases across four client subnets |
| Portal by name from Student and WiFi-Student | Both displayed the custom notice board |
| All five clients to the server | ICMP replies received |
| Faculty to Admin | First packet failed, retry succeeded |
| Student and WiFi-Student to Admin | Blocked, two deny matches on ACL 110 |
| Library to Admin and Faculty | Blocked, one match for each deny rule on ACL 120 |

To reproduce a packet test, click **Add Simple PDU** (closed envelope), then the source and destination devices. Compare the results at the bottom right. Check the router with `show access-lists` and `show ip dhcp binding`. Counters and leases may change when the file is reopened.

## Rebuild the lab from scratch

1. Place and cable the devices using page 2 of the [guide](Campus-Network-Guide.pdf).
2. Paste [SW-CORE.txt](SW-CORE.txt), [SW-ACCESS.txt](SW-ACCESS.txt) and [R-CAMPUS.txt](R-CAMPUS.txt) into their respective device CLIs at the initial `>` prompt. Decline the router setup dialog if prompted.
3. Give Server-PT address `10.10.50.10/24` with gateway `10.10.50.1`. Enable DNS, add an A record for `portal.campus.test` pointing to that IP, and enable HTTP. Replace the default page with [index.html](index.html).
4. Configure the access point and tablet for `Campus-Lab` with the lab-only WPA2 settings on page 5. Select DHCP on all clients.
5. Save the topology as `University-Campus.pkt`.

## Demo in one minute

1. Open the portal by name from the student PC. Look for the library opening hours.
2. On the admin PC, enter `ipconfig` and note the actual address.
3. Ping that address from the faculty PC, then the student PC. Only the faculty PC should receive replies. Repeat once if ARP is still resolving.
4. On the router, run `show access-lists` and inspect ACL 110. Use Simulation mode to follow the student packet to the router.

The ACLs are stateless. A reply from a student to an administrator is also blocked. The lab has a single router and server and does not model Internet access or a production records database.

## Verification

Run `python verify.py` with Python 3. The six offline tests check subnet and gateway consistency, DHCP options, switch ports, trunk lists, 20 directional policy cases and the portal text. They do not start Packet Tracer or send packets.

**Author** — Pranjal Thapa, DBS Global University

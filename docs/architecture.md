# Architecture and trust boundaries

See the [architecture diagram and VM sizing](../README.md#architecture). The proof of concept used one AWS Availability Zone and four subnet roles.

| Boundary | Purpose |
| --- | --- |
| Public WAN | VM1 WAN interface and internet gateway path. Public HTTP and HTTPS enter here. |
| Firewall LAN | VM1 LAN interface and next hop for private instance internet egress. |
| Private application | VM2 runs Nginx and application containers. App ports are published only on host loopback. |
| Private database | VM3 hosts PostgreSQL without a public IPv4 address. |

VM1 uses Linux forwarding and nftables for DNAT on incoming web traffic and NAT on outbound traffic. VM2 handles TLS and the HTTP-to-HTTPS redirect. Its PostgreSQL traffic uses the local VPC route directly to VM3. Administrators reach VM2 and VM3 using SSH ProxyJump through VM1 with private keys held on their workstations.

| Flow | Path |
| --- | --- |
| Web ingress | Client → VM1 WAN → VM2 Nginx on TCP 80 or 443. |
| Container routing | Nginx → loopback ports published by VM2 containers. |
| Database | VM2 → VM3 on private TCP 5432 using TLS. |
| Administration | Team workstation → VM1 → VM2 or VM3 on TCP 22. |
| Internet egress | VM2 or VM3 → VM1 LAN → VM1 WAN → internet gateway. |

The [network design](../infrastructure/network/design.md) and [firewall design](../infrastructure/firewall/design.md) describe the controls. The [validation record](validation.md) distinguishes documented intent from observed outcomes.

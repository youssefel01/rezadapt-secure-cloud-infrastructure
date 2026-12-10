# Firewall design

This is a conceptual nftables policy for VM1. The deployed ruleset and interface configuration were unavailable for export.

| Function | Intended policy |
| --- | --- |
| Input | Restrict SSH to administrator sources. Accept established and related flows. |
| Forwarding | Permit explicitly approved new web connections from WAN to VM2 and approved outbound connections from the private network. Accept established and related traffic. Deny other forwarded traffic by default. |
| Destination NAT | Forward TCP 80 and 443 from WAN to the VM2 Nginx listener. TLS remains encrypted until Nginx. |
| Source NAT | Translate approved private internet egress at VM1's WAN interface. |
| Bastion | Use SSH ProxyJump to reach private hosts. Keep keys on administrator workstations and verify host keys. |

Prepare the WAN and LAN interfaces and enable IPv4 forwarding. Match the new lab's interface names and private addresses when translating this design into rules. Check the planned forward and return paths together with the VPC routes and security groups. Keep a working administrative session during rule changes and verify the new path before removing the old one.

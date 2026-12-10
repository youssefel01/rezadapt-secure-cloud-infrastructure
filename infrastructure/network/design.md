# Network design

This design describes an independent lab. Allocate non-overlapping address ranges for its WAN, firewall LAN, application, and database subnets within a VPC.

| Route table | Default route | VPC-local destinations |
| --- | --- | --- |
| Public WAN | Internet gateway | Local VPC routing |
| Firewall LAN | As required by the appliance and its ENI design | Local VPC routing |
| Private application and database | VM1 LAN network interface | Local VPC routing |

Configure the appliance source/destination checks to permit forwarding on its relevant interfaces. Ensure return traffic for forwarded connections passes through VM1. Use the private VPC-local route for the application-to-database connection. [AWS example route tables](https://docs.aws.amazon.com/vpc/latest/userguide/route-table-options.html)

Use stateful security groups at the interface to allow public TCP 80 and 443 at VM1, SSH from the approved administrator network, forwarded web traffic at VM2, and TCP 5432 at VM3 from VM2. Allow SSH from the bastion to the two private machines. Choose the VM2 ingress rule based on the source addresses visible after translation. Referencing the firewall's security group does not describe the original client source on a path that preserves it. Stateless NACLs must account for both directions and the return port ranges for allowed connections. [AWS middlebox routing](https://docs.aws.amazon.com/vpc/latest/userguide/middlebox-routing-console.html)

Confirm the new subnets' actual route table and NACL associations in the independent environment. The original AWS resource definitions and association records were unavailable for export.

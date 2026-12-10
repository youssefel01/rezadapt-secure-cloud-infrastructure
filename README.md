# Designing and Deploying Secure Cloud Infrastructure on AWS

**ENIAD · Cloud Computing and Virtualization · 2026–2027**  
**Authors:** Youssef El Yarchouhi and Riham BOUCHIHA 
**Presentation:** December 7, 2026

The project explored how to host a web workload while separating network, application, and database responsibilities, protecting traffic, and checking container images before release. The proof of concept used three AWS EC2 instances in Stockholm (`eu-north-1`), in one Availability Zone. RezAdapt was the demonstration workload. [Deployed lab](https://lab.rezadapt.com/)

> RezAdapt is a proprietary application used as a demonstration workload. This repository documents the infrastructure, deployment, and validation of the academic project. The application source is private.

## Architecture

```mermaid
flowchart LR
    Browser[Web client]
    Admin[Team workstation]
    Internet[Internet services]
    subgraph VPC[AWS VPC · single Availability Zone]
        subgraph WAN[Public WAN subnet · reused]
            FW1[VM1 · public WAN interface]
        end
        subgraph LAN[Firewall LAN subnet]
            FW2[VM1 · private LAN interface]
        end
        subgraph APP[Private application subnet]
            App[VM2 · Nginx TLS and Docker Compose]
        end
        subgraph DB[Private database subnet]
            Db[VM3 · PostgreSQL 16]
        end
        FW1 --- FW2
    end
    Browser -->|HTTPS 443 via DNS| FW1
    FW2 -->|Forwarded HTTP and HTTPS| App
    App -->|Private VPC route · PostgreSQL TLS 5432| Db
    Admin -.->|SSH ProxyJump| FW1
    FW2 -.->|Administrative SSH| App
    FW2 -.->|Administrative SSH| Db
    App ==>|Outbound traffic| FW2
    Db ==>|Outbound traffic| FW2
    FW1 ==>|Outbound NAT| Internet
```

| VM | Resources | Role |
| --- | --- | --- |
| VM1 | `t3.micro` | Linux router, nftables firewall, NAT, and SSH bastion. Two network interfaces and the only public IPv4 address. |
| VM2 | `t3.small`, 2 GiB RAM, 25 GiB gp3 | Host Nginx terminates TLS. Docker Compose runs the frontend and backend with loopback port bindings. |
| VM3 | `t3.micro`, 1 GiB RAM, 15 GiB storage | Private PostgreSQL 16. The application connects through local VPC routing. |

All three VMs used Ubuntu Server 24.04 LTS. The VMs separated network, application, and storage responsibilities. Containers packaged the application dependencies for repeatable builds on VM2.

## Deployment and security

- **Network.** VM1 used nftables to forward incoming HTTP and HTTPS to VM2 and translate outbound traffic from private instances. VM2 connected directly to VM3 over the VPC's local route. Security groups provided stateful filtering at network interfaces, and network ACLs provided stateless filtering at subnet boundaries.
- **Administration.** The team used SSH ProxyJump through VM1 to reach the private instances. SSH private keys stayed on the administrators' workstations.
- **Application and TLS.** On VM2, Docker Compose ran the Next.js frontend and Django backend on host loopback ports. Nginx proxied browser requests to the containers, terminated TLS with a Let's Encrypt certificate managed by Certbot, and redirected HTTP to HTTPS.
- **Database.** VM3 ran PostgreSQL 16 on the private network. Django connected over TLS using a dedicated database account and applied migrations. The application used a restricted environment file for credentials.

## CI, validation, and limits

During the project, GitHub Actions built the private RezAdapt frontend and backend images, ran Django tests, and used Trivy to fail the configured check on HIGH or CRITICAL findings. Initial findings led to dependency updates and Ubuntu 24.04 runtime images. Subsequent checks passed. EC2 deployment was manual, and the deployed image digests were not verified against the CI artifacts.

During the deployment, the team verified SSH access to the private instances, outbound connectivity through VM1, healthy containers on VM2, PostgreSQL authentication over TLS, successful migrations, and an HTTP 200 response over public HTTPS. Reboot behavior and NACL associations were not independently verified.

The single-AZ design has no high availability. ModSecurity with OWASP CRS, Wazuh monitoring, automated deployment of scanned images by digest, and multi-AZ redundancy remain future work.

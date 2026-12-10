# Designing and Deploying Secure Cloud Infrastructure on AWS

**ENIAD · Cloud Computing and Virtualization · 2026–2027**  
**Authors:** Youssef El Yarchouhi and [teammate name to be added]  
**Presentation:** December 7, 2026

The project explored how to host a web workload while separating network, application, and database responsibilities, protecting traffic, and checking container images before release. The proof of concept used three AWS EC2 instances in Stockholm (`eu-north-1`), in one Availability Zone. RezAdapt was the demonstration workload.

> RezAdapt is a proprietary application used as a demonstration workload. Its application source code is not distributed in this repository. The shareable infrastructure resources, documentation, and independent demo illustrate the principles of the academic project.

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

All three VMs used Ubuntu Server 24.04 LTS. VMs separate host, network, and storage responsibilities. Containers package application dependencies for repeatable builds and run within VM2. DNS pointed to VM1, and Let's Encrypt certificates managed by Certbot were installed on VM2. Security groups filter traffic at the interface and are stateful. Network ACLs filter at the subnet and are stateless. [Architecture and trust boundaries](docs/architecture.md)

## Repository guide

| Path | Contents |
| --- | --- |
| [docs/](docs/) | Architecture, independent deployment runbook, and validation evidence. |
| [infrastructure/](infrastructure/) | Network and firewall designs, plus illustrative Nginx and PostgreSQL examples. |
| [demo/](demo/) | Original HTTP service, Docker and Compose setup, optional private database, and tests. |
| [Demo CI](.github/workflows/demo-ci.yml) | GitHub Actions tests, image build, loopback smoke check, and Trivy scan. |

## Run the independent demo

You need Docker Engine with the Compose plugin, internet access to fetch the public base image and packages, and `curl` for the HTTP checks. Use a free host port, `8088` by default. Python 3 is needed for the host-side tests, and OpenSSL is used to generate passwords for the optional database.

```bash
cd demo
cp -n .env.example .env
docker compose up --build -d --wait
curl -fsS http://127.0.0.1:8088/
curl -fsS http://127.0.0.1:8088/healthz
curl -fsS http://127.0.0.1:8088/readyz
python3 -m unittest discover -s tests -v
docker compose down
```

The default demo listens on the local machine. Readiness reports `database: disabled` in this mode. The [demo guide](demo/README.md) covers the isolated PostgreSQL option, passwords, and cleanup. To reproduce the cloud layout, follow the [independent deployment runbook](docs/deployment.md) with your own instances, networking, DNS, and certificates.

## CI, validation, and limits

During the project, GitHub Actions built the private RezAdapt frontend and backend images, ran Django tests, and used Trivy to fail the configured check on HIGH or CRITICAL findings. Initial findings led to dependency updates and Ubuntu 24.04 runtime images. Subsequent checks passed. EC2 deployment was manual, and the deployed image digests were not verified against the CI artifacts.

The export's workflow builds one independent demo image, checks it on runner loopback, and scans that same image with Trivy. It fails on HIGH or CRITICAL findings, including unfixed ones, and scanner errors. [Trivy exit-code behavior](https://trivy.dev/docs/latest/configuration/others/#exit-code)

The [validation record](docs/validation.md) separates the team's historical AWS observations from checks run on this export. The single-AZ design does not provide high availability. Teacher approval for submitting the infrastructure and demo in place of the application source is pending.

Future work includes ModSecurity with OWASP CRS, Wazuh monitoring, automated deployment of scanned images by digest, and multi-AZ redundancy.

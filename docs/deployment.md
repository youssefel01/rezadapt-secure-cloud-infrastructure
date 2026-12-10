# Independent AWS lab deployment

These steps describe a new lab. Provisioning AWS resources requires an account, permission to use it, and a budget. Use synthetic data and your own non-production DNS and certificates.

1. Provision the subnets and instances from the [architecture](architecture.md) and [network design](../infrastructure/network/design.md). Assign a public IPv4 address to VM1 and verify authorized SSH access to both private VMs through the bastion. On VM1 implement the [conceptual firewall policy](../infrastructure/firewall/design.md) and check outbound access and routing from the private machines.
2. Install PostgreSQL 16 on VM3. Follow the [database design](../infrastructure/database/design.md) for the probe user, TLS, and the application-only network path. Use a certificate that matches your lab database hostname.
3. On VM2 install Docker with Compose and Nginx. Copy in this standalone export. From `demo/`, create `.env` from the template with mode `0600`. Set `PGHOST` to the independent lab database hostname and set `DEMO_DB_PASSWORD` to the VM3 probe password. Place the CA's **public** certificate at `certs/db-ca.crt` with read access for the container. Start the container and verify the database connection:

   ```bash
   docker compose -f compose.yaml -f compose.tls.yaml config --quiet
   docker compose -f compose.yaml -f compose.tls.yaml up -d --build --wait
   curl -fsS http://127.0.0.1:8088/healthz
   curl -fsS http://127.0.0.1:8088/readyz
   ```

4. Adapt the [Nginx example](../infrastructure/nginx/demo.conf.example) to the independent hostname and certificate paths. The template listens on host loopback. For approved lab ingress, bind to VM2's private interface and configure VM1 to forward TCP 80 and 443 to it. Point the lab's DNS record to VM1. Obtain or install a certificate for the actual hostname and test Nginx configuration before reloading. The reserved example hostname cannot receive a public certificate. The sample limits the database readiness endpoint to loopback clients.
5. Verify that HTTP redirects to HTTPS and that the normal demo page responds over verified TLS. Confirm that VM3 is reachable from the application path and inaccessible from the public internet. Record the commit, image IDs, and which checks were actually run.

The workflow builds and scans the demo image on GitHub. A manual deployment build is a separate image build. Restrict access to effective Compose configuration and container inspection output because they can include private environment values.

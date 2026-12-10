# Validation and evidence

## Presented deployment

The team reported these observations during implementation of the setup presented on December 7, 2026:

- Administrative SSH through VM1 and private VM internet egress via the firewall worked.
- Both application containers reported healthy on VM2.
- The application VM authenticated to PostgreSQL over TLS and Django migrations created tables.
- The public HTTPS endpoint returned HTTP 200.
- After frontend dependency and base image updates, the private GitHub Actions image checks passed. Deployment remained manual.

The historical observations do not verify a reboot, NACL associations, or exact equivalence between the deployed and scanned image digests. The presentation did not include high availability, a WAF, Wazuh, or automated delivery.

## Standalone export

The export has an [in-memory HTTP test suite](../demo/tests/test_server.py) and a [demo workflow](../.github/workflows/demo-ci.yml). See the [demo guide](../demo/README.md) for the live local smoke test commands. This demonstration uses synthetic data and a separately configured environment.

| Check | Result during export preparation |
| --- | --- |
| HTTP test suite | Six tests passed, including a repeat from a copy outside the application checkout. |
| Static checks | Parsed YAML and Python, checked shell syntax, verified relative Markdown links and anchors, and reviewed Compose isolation and the Trivy policy. |
| Sensitive material | Checked for known credential patterns, original repository URLs and live domains, non-example IPv4 addresses, symlinks, and Git metadata. |
| Live container and scanner checks | Docker integration was unavailable, the local sandbox denied loopback socket binding, and Trivy, PostgreSQL, and Nginx were unavailable locally. Image builds, live HTTP and PostgreSQL checks, and the hosted workflow remain unverified for this export. |

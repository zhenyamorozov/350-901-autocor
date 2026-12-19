Problems of self-signed certs:
* Scripts fail without `--insecure` flag: curl, ansible, python
* Users trained to ignore warnings
* Security audits fail compliance
* MITM attacks become possible

Certificate deployment workflow:
1. Generate key pair (private/public)
2. Create certificate signing request (CSR)
3. Get certificate signed by CA
4. Install the signed certificate
5. Monitor for expiration / Automate renewal

Trust flow:
1. **Connect** - browser connects to the server.
2. **Receive Certificate** - server responds with the cert and intermediate CAs certs to complete the cert chain. Cert contains: public key, identity information, digital signature.
3. **Verify Certificate** - browser performs validation checks: signature verification, root CA trust, validity period

PKI components:
* CA - Certificate Authority
    * Foundation of trust
	* Verifies identity of certificate requesters
	* Signs certificates with its private key
	* CA's own certificate is self-signed and distributed to trust stores
* RA - Registration Authority
	* For larger deployments
	* Handles identity verification separately from certificate signing
	* Validates that requests come from legitimate sources
	* Forwards approved requests to CA
* Certificate - contains X.509V3 data structure:
	* Subject name (domain name)
	* Public key (others use to encrypt data sent to this server)
	* Issuer name (identifies the issuer CA)
	* Validity period (`not-before`, `not-after`)
	* Serial number (unique, assigned by CA)
	* Signature
* Private Key
	* Paired with the public key that is signed by the cert
	* Used to decrypt data coming to the server
* Trust Store
	* In browser or OS
	* Windows - own store
	* macOS - Keychain
	* Linux - `/etc/ssl/certs` or other locations
	* Firefox - maintains own store
	* For internal CAs, must add it to the trust store on all client devices

Certificate signing workflow:
![Certificate Signing Request Workflow](images/Certificate_Signing_Request_Workflow.png)

Trust chains and Intermediary CAs:
![PKI Certificate Hierarchy](images/PKI_Certificate_Hierarchy.png)

Certificate revocation:
* CRL - Certificate Revocation Lists
	* CA periodically publishes signed list of revoked certs serial numbers
	* CRL URLs are embedded in certificates in 'CRL Distribution Points' extension
* OCSP - Online Certificate Status Protocol
	* provides real-time revocation checking
	* client sends cert serial number, OCSP responder replies with "good", "revoked", or "unknown"

TLS and certificate validation:
![TLS Handshake with PKI Validation](images/TLS_Handshake_with_PKI_Validation.png)


**Perfect Forward Secrecy (PFS)**
*If a server's private key is stolen today, can the thief decrypt traffic captured last year?*
If PFS is enables, a new key is generated for every new connection with Diffie-Hellman.

**HTTP Strict Transport Security (HSTS)**
Header sent by the server that tells to not try to connect via HTTP, always use HTTPS.
# Certificate authorities

Public:
* Let's Encrypt - free, 90-days validity. ACME protocol for automated renewal.
* DigiCert, Sectigo, GlobalSign - commercial CAs. Stronger validation, longer validity.
Internal:
* Microsoft Active Directory Certificate Services:
	* Deep Windows integration
	* Auto-enrollment for domain computers
	* Web enrollment for manual requests
	* Familiar to Windows administrators
	* Windows license required
	* Web enrollment required IIS
* EJBCA - Enterprise Java Beans Certificate Authority:
	* Full-featured PKI (CRL, OCSP, SCEP, EST, ACME)
	* Web administration interface
	* Available as Docker container
	* Supports Hardware Security Modules (HSM)
	* Steeper learning curve
	* Java-based, requires application server knowledge
* Smallstep step-ca
	* Simple deployment (single binary or Docker container)
	* Excellent CLI tooling
	* ACME support for automated cert management
	* SSH certificate support
	* Open-source
	* Newer project, smaller community than EJBCA
	* Designed for automated workflows
* HashiCorp Vault PKI
	* Integrates with existing Vault deployment
	* API-first design
	* Short-lived certs, less revocation concerns
	* Strong access control with Vault policies
	* Requires Vault infrastructure
	* Different operational model than traditional CAs


# Cert deployment flow

Step 1 - Generate key pair:
``` sh
openssl genrsa -out server.key 4096
```

Step 2 - Generate CSR (Certificate Signing Request):
``` sh
openssl req -new -key server.key -out server.csr
```
Will ask for domain name, country, locality, organization,..

Step 3 - Submit to CA
* Manual submission
	* Web interface
	* CLI
	* Includes various verification methods
* Automated submission
	* SCEP - common for network devices, supported by Cisco ISE and most CAs
	* EST (Enrollment over Secure Transport) - more secure successor of SCEP
	* ACME (Automated Certificate Management Environment) - used by Let's Encrypt, supported by step-ca and EJBCA

Step 4 - Install certificates
Configure application to use:
* Server private key
* Signed Certificate
* Intermediary CA certificates chain
Can group your cert with CA certs in a bundle (single `.pem` file)

Step 5 - Lifecycle
* Track expiration dates. Use Prometheus to probe HTTPS applications and alert on certificates that are about to expire.
* Automate renewal process. Use ACME or similar protocols.

# CSR submission

ACME - Automated Certificate Management Environment
* protocol that automates issuance of certs
* used by Lets Encrypt and others
* software agent (client) proves the ownership to the CA

ACME challenge types:
* **HTTP-01**
	* CA looks for a specific file `http://example.com/.well-known/acme-challenge/xyz`
	* File contains a token
	* Cannot be used for wildcards (`*.example.com`)
* **DNS-01**
	* CA looks up a DNS record `_acme-challenge.example.com`
	* DNS zone contains a TXT record with the token
	* Proves control over the entire zone `*.example.com`
* **TLS-ALPN01**
	* Uses TSL extension ALPN to negotiate a handshake
	* Server must support ALPN-extension
	* Client and server perform TLS handshake, server proves ownership by signing a piece of data with a private key

# Ubuntu

OS-level cert storage: `/etc/ssl/certs`

![Linux CA Certificates Directory Listing](images/Linux_CA_Certificates_Directory_Listing.png)

Contains symlinks to actual cert files:
* Human-friendly name
* Hash for quick machine-search
Actual cert files: `.crt` or `.pem`

Recalculate and display cert hash:
``` sh
openssl x509 -in /usr/share/ca-certificates/mozilla/TunTrust_Root_CA.crt -noout -hash
fd64f3fc
```

Display the subject field:
``` sh
openssl x509 -in /usr/share/ca-certificates/mozilla/TunTrust_Root_CA.crt -noout -subject
subject=C = TN, O = Agence Nationale de Certification Electronique, CN = TunTrust Root CA
```

Display the entire cert:
``` sh
openssl x509 -in /usr/share/ca-certificates/mozilla/TunTrust_Root_CA.crt -noout -text
Certificate:
    Data:
        Version: 3 (0x2)
        Serial Number:
            13:02:d5:e2:40:4c:92:46:86:16:67:5d:b4:bb:bb:b2:6b:3e:fc:13
        Signature Algorithm: sha256WithRSAEncryption
        Issuer: C = TN, O = Agence Nationale de Certification Electronique, CN = TunTrust Root CA
        Validity
            Not Before: Apr 26 08:57:56 2019 GMT
            Not After : Apr 26 08:57:56 2044 GMT
        Subject: C = TN, O = Agence Nationale de Certification Electronique, CN = TunTrust Root CA
        Subject Public Key Info:
            Public Key Algorithm: rsaEncryption
                Public-Key: (4096 bit)
                Modulus:
                    00:c3:cd:d3:fc:bd:04:53:dd:0c:20:3a:d5:88:2e:
```

# 🧪 Deploy certificate for Cisco ISE

🔓 `ise.local`

Administration > Certificates > Certificate Signing Requests
* Node: `ise`
* Common Name (CN): `ise.local`
* Subject Alternative Name (SAN): `ise.local`, `ise.cisco.com`, `10.1.1.30`

Generate and save CSR file `.pem`: 
```
$ cat Downloads/ISE_CSR.pem 
-----BEGIN CERTIFICATE REQUEST-----
MIIFNTCCAx0CAQAwZzESMBAGA1UEAxMJaXNlLmxvY2FsMQ8wDQYDVQQLEwZNeSBM
.....
NKRO4E4Sq8EW7mh120oQ41wOJgevHYkjiZVseIArR0vIAiyjdHNCPRo=
-----END CERTIFICATE REQUEST-----
```

Check pre-installed CA certificate. Confirm it is trusted by both parties:
* ISE: Certificates > Trusted Certificates > "BusinessRootCA"
* Chrome: chrome://settings/certificates > Authorities > "BusinessRootCA"

Sign the CSR with EJBCA:
* https://ejbca.local/ejbca/ra
* Request New Certificate > Make New Request
	* Certificate subtype: `SERVER`
	* CA: `BusinessRootCA`
	* Key-pair generation: `Provided by user`
	* Upload or paste CSR
	* Username: `admin`
	* Download PEM and save as `ISE_CERT_SIGNED.pem`

Import the signed cert into ISE:
* Administration > Certificates > Certificate Signing Requests
* Select the created CSR > Bind Certificate
* Friendly Name: `ise-admin-portal`
* Usage: `Admin`

Server Restart:
🔒`ise.local`



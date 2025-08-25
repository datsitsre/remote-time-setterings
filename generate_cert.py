from secure_time_server import CertificateManager, SecurityConfig
config = SecurityConfig()
cert_manager = CertificateManager(config)
ca_cert, ca_key = cert_manager.generate_ca_certificate()
with open('certs/ca.crt', 'wb') as f: f.write(ca_cert)
with open('certs/ca.key', 'wb') as f: f.write(ca_key)
print('CA certificate generated')
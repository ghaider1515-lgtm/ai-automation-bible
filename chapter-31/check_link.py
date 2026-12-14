"""Ephemeral loopback integration. Installs no certificates in system trust."""
from pathlib import Path
import subprocess
import tempfile
from threading import Thread
from backend31 import serve, HERE


def main():
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        key, cert, config = root/"key.pem",root/"cert.pem",root/"tls.cnf"
        config.write_text("""[req]
prompt=no
distinguished_name=demo
x509_extensions=local
[demo]
CN=localhost
[local]
subjectAltName=IP:127.0.0.1
basicConstraints=critical,CA:FALSE
extendedKeyUsage=serverAuth
""")
        subprocess.run(["openssl","req","-x509","-newkey","rsa:2048","-nodes","-days","1",
                        "-config",str(config),"-keyout",str(key),"-out",str(cert)],
                       check=True,timeout=20,capture_output=True)
        with serve(cert,key,0) as server:
            thread = Thread(target=server.serve_forever,daemon=True)
            thread.start()
            try:
                subprocess.run(["dart","run","tool/connect.dart",str(cert),str(server.server_port)],
                               cwd=HERE/"app",check=True,timeout=35)
            finally:
                server.shutdown()
                thread.join(timeout=5)


if __name__=="__main__":
    main()

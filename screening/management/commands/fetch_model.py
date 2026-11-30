import os
import ssl
import time
import urllib.request

from django.core.management.base import BaseCommand, CommandError

from screening.ml.onnx_backend import FOLD_FILES, WEIGHTS_DIR

BASE_URL = "https://huggingface.co/senanurcetin/aptos-retinopathy-grader/resolve/main/{name}"


class Command(BaseCommand):
    help = "Download the five ONNX model files (about 80 MB) into screening/ml/weights/."

    def add_arguments(self, parser):
        parser.add_argument("--force", action="store_true", help="Re-download files that already exist")

    def handle(self, *args, **options):
        WEIGHTS_DIR.mkdir(parents=True, exist_ok=True)
        # Behind a network that re-signs HTTPS, set NETRA_CA_FILE (or SSL_CERT_FILE) to its CA .pem.
        cafile = os.environ.get("NETRA_CA_FILE") or os.environ.get("SSL_CERT_FILE")
        context = ssl.create_default_context(cafile=cafile) if cafile else ssl.create_default_context()

        for path in FOLD_FILES:
            if path.exists() and not options["force"]:
                self.stdout.write(f"{path.name}: already present")
                continue
            self._download(BASE_URL.format(name=path.name), path, context)
        self.stdout.write(self.style.SUCCESS("Model ready. Set DR_BACKEND=auto (default) to use it."))

    def _download(self, url, dest, context, attempts=8):
        tmp = dest.with_suffix(".part")
        for attempt in range(1, attempts + 1):
            try:
                with urllib.request.urlopen(url, context=context, timeout=120) as resp, open(tmp, "wb") as out:
                    while chunk := resp.read(1 << 20):
                        out.write(chunk)
                if tmp.stat().st_size < 1_000_000:
                    raise OSError("downloaded file is suspiciously small")
                tmp.replace(dest)
                self.stdout.write(f"{dest.name}: downloaded")
                return
            except OSError as exc:
                self.stderr.write(f"{dest.name}: attempt {attempt}/{attempts} failed ({exc})")
                time.sleep(2)
        raise CommandError(f"Could not download {dest.name}")

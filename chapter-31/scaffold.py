"""Generate platform folders in a new location with your installed Flutter SDK."""
import argparse
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parent / "app"


def create(dest):
    dest.mkdir(mode=0o700,exist_ok=False)
    flutter = shutil.which("flutter")
    if not flutter:
        raise RuntimeError("install Flutter first")
    subprocess.run([flutter,"create","--no-pub","--empty","--platforms=android,ios",
                    "--project-name","pocket_desk",str(dest)],check=True,timeout=180)
    for path in ("pubspec.yaml","pubspec.lock","lib/main.dart","lib/desk.dart","test/desk_test.dart"):
        (dest/path).parent.mkdir(exist_ok=True)
        shutil.copyfile(ROOT/path,dest/path)
    manifest = dest/"android/app/src/main/AndroidManifest.xml"
    body = manifest.read_text()
    if "android.permission.INTERNET" not in body:
        assert "<application" in body
        body = body.replace("<application",'<uses-permission android:name="android.permission.INTERNET"/>\n    <application',1)
        manifest.write_text(body)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("dest",type=Path)
    create(parser.parse_args().dest.resolve())

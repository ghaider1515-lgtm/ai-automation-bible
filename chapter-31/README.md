# P24 · Pocket Desk

Advanced, 50 minutes after installing the platform SDKs. Flutter UI, pure Dart example-based classification, local reference extraction and a Python word-count classifier behind a private demonstration endpoint. Use only fictional notes. Figures 31.1–31.3 describe the settings and tests. The app starts offline and stores no case records.

## Install and verify

Use a development computer with Python 3.14, the full companion tree, Flutter 3.50.3 with Dart 3.14.3, Git and the platform toolchains reported by flutter doctor. The HTTPS test also needs OpenSSL or LibreSSL. Xcode on macOS is needed for iOS. Install the Android SDK for Android. Start inside chapter-31 and use python for your Python 3.14 interpreter. Use a new destination path for the generated app.

```sh
# book-start tests
flutter doctor
cd app
flutter pub get
flutter analyze
flutter test
cd ..
python check_link.py
python scaffold.py pocket_desk
cd pocket_desk
flutter pub get
flutter run
# book-end tests
```

Select a connected test device for the last step. To build without launching, use `flutter build ios --simulator` on a prepared Mac or `flutter build apk --debug` with the Android toolchain. The scaffold script uses Flutter's empty template, adds the Android internet permission and copies reviewed sources and tests. It needs a fresh directory. Do not replace an existing app.

A suggests delivery, B repair and C review. Changing any note removes the remote option unless the note exactly matches a practice sample. Text processing extracts one REF code. No case is sent or changed. The UI tests check stale responses and failures. Run `python -m unittest discover -s tests -p test_pocket.py -v` from the companion root for Python checks.

## Private backend

check_link.py starts backend31.py on loopback, generates an ephemeral key pair, tests three actual HTTPS requests using the Dart client in app/tool/connect.dart, then shuts down. No system trust store changes. This helper needs a working Dart command in PATH. The server uses the shared projects/inbox training data. The expected results are A delivery, B repair, C review.

The UI only enables comparison if DESK_URL is set at build time. For a controlled demonstration use an approved private HTTPS gateway with a certificate trusted by the test device, a short timeout, rate limiting and an access policy. Forward only POST /route to the local HTTPS backend on the same host. Give that backend a certificate the gateway verifies. Start it with `python backend31.py` followed by the certificate and private key file paths outside the project. Set the shell variable DESK_URL to your approved full HTTPS route and launch with `flutter run --dart-define=DESK_URL="$DESK_URL"`. Do not disable certificate validation or put secrets in the application. A phone's loopback address refers to the phone. The standalone lab server binds only to the computer's loopback. The device gateway path has not been deployed.

The button sends only a sample ID, which identifies a known synthetic note. Server unavailability leaves the local result visible. A stale response is discarded. Keep the practice server private. It does not implement public authentication. No service fee for the local lab. Budget hosting and data transfer separately if adding a gateway.

## Device checks and cleanup

Run the same cases offline and with a network interruption. Measure release size, launch time, thermal state and battery change on representative real devices. A simulator build is insufficient for those conclusions. Discard the temporary app and test records, stop any gateway and server, and remove only lab credentials and test installations. For the next iteration add a native availability check and cancellation of an in-flight request. See solutions.md.

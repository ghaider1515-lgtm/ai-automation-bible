import 'dart:io';
import 'package:http/io_client.dart';
import 'package:pocket_desk/desk.dart';

Future<void> main(List<String> args) async {
  final trust = SecurityContext()..setTrustedCertificates(args.first);
  final socket = HttpClient(context: trust)..findProxy = (_) => 'DIRECT';
  final client = IOClient(socket);
  final uri = Uri.parse('https://127.0.0.1:${args.last}/route');
  try {
    for (final id in samples.keys) {
      final predicted = await compareSample(client, uri, id);
      if (predicted != classify(samples[id]!)) {
        throw StateError('Unexpected route');
      }
      stdout.writeln('$id -> $predicted');
    }
  } finally {
    client.close();
  }
}

import 'dart:convert';
import 'package:http/http.dart' as http;

const samples = {
  'A': 'REF-204\nLate parcel tracking',
  'B': 'REF-205\nCracked screen repair',
  'C': 'REF-206\nNeed advice',
};
const examples = {
  'parcel tracking order': 'delivery',
  'late parcel delivery': 'delivery',
  'cracked screen repair': 'repair',
  'battery replacement repair': 'repair',
};

Set<String> words(String note) => RegExp(
  r'[a-z]+',
).allMatches(note.toLowerCase()).map((match) => match.group(0)!).toSet();

// book-start score
int overlap(Set<String> input, String example) {
  return input.intersection(words(example)).length;
}
// book-end score

String classify(String note) {
  if (note.length > 300) return 'review';
  final input = words(note);
  var best = 0;
  final labels = <String>{};
  for (final item in examples.entries) {
    final count = overlap(input, item.key);
    if (count > best) {
      best = count;
      labels.clear();
    }
    if (count == best) labels.add(item.value);
  }
  return best >= 2 && labels.length == 1 ? labels.single : 'review';
}

String reference(String note) {
  final hits = RegExp(r'\bREF-\d{3}\b').allMatches(note).toList();
  return hits.length == 1 ? hits.single.group(0)! : 'Check reference';
}

String? eligible(String note) {
  for (final entry in samples.entries) {
    if (note == entry.value) return entry.key;
  }
  return null;
}

Future<String> compareSample(
  http.Client client,
  Uri endpoint,
  String id,
) async {
  if (!samples.containsKey(id) ||
      endpoint.scheme != 'https' ||
      endpoint.host.isEmpty ||
      endpoint.userInfo.isNotEmpty ||
      endpoint.hasQuery ||
      endpoint.hasFragment ||
      endpoint.path != '/route') {
    throw ArgumentError('Check the sample endpoint');
  }
  // book-start request
  final request = http.Request('POST', endpoint)
    ..followRedirects = false
    ..headers['Content-Type'] = 'application/json'
    ..body = jsonEncode({'sample': id});
  // book-end request
  final reply = await client.send(request).timeout(const Duration(seconds: 5));
  if (reply.statusCode != 200) throw const FormatException();
  final bytes = <int>[];
  await for (final part in reply.stream.timeout(const Duration(seconds: 5))) {
    if (part.length + bytes.length > 512) throw const FormatException();
    bytes.addAll(part);
  }
  final data = jsonDecode(utf8.decode(bytes));
  if (data is! Map ||
      data.length != 2 ||
      data['sample'] != id ||
      !const {'delivery', 'repair', 'review'}.contains(data['route'])) {
    throw const FormatException();
  }
  return data['route'] as String;
}

import 'dart:async';
import 'dart:convert';
import 'package:material_ui/material_ui.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:pocket_desk/desk.dart';
import 'package:pocket_desk/main.dart';

void main() {
  test('local evidence and references', () {
    expect(samples.values.map(classify), ['delivery', 'repair', 'review']);
    expect(classify('parcel tracking screen repair'), 'review');
    expect(reference(samples['A']!), 'REF-204');
    expect(reference('REF-107 REF-106'), 'Check reference');
    expect(eligible('edited'), isNull);
  });
  test('transport sends an ID only', () async {
    final url = Uri.parse('https://example.invalid/route');
    final client = MockClient((req) async {
      expect(jsonDecode(req.body), {'sample': 'B'});
      return http.Response('{"sample":"B","route":"repair"}', 200);
    });
    expect(await compareSample(client, url, 'B'), 'repair');
    await expectLater(compareSample(client, url, 'text'), throwsArgumentError);
    await expectLater(
      compareSample(client, url.replace(scheme: 'http'), 'B'),
      throwsArgumentError,
    );
    for (final body in [
      '{}',
      '{"sample":"C","route":"repair"}',
      '{"sample":"B","route":"send"}',
      'a' * 513,
    ]) {
      final bad = MockClient((_) async => http.Response(body, 200));
      await expectLater(compareSample(bad, url, 'B'), throwsFormatException);
    }
  });
  testWidgets('edits stay local and invalidate old replies', (tester) async {
    final calls = <String>[];
    final result = Completer<String>();
    await tester.pumpWidget(
      PocketDesk(
        remote: (id) {
          calls.add(id);
          return result.future;
        },
      ),
    );
    expect(calls, isEmpty);
    expect(find.text('Local suggestion · delivery'), findsOneWidget);
    await tester.ensureVisible(find.text('Send ID A'));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Send ID A'));
    await tester.pump();
    expect(calls, ['A']);
    await tester.enterText(find.byType(TextField), 'Edited note');
    result.complete('delivery');
    await tester.pumpAndSettle();
    expect(find.textContaining('Backend suggestion'), findsNothing);
    expect(find.textContaining('Send ID'), findsNothing);
    expect(calls, ['A']);
  });
  testWidgets('offline fallback and sample switching', (tester) async {
    await tester.pumpWidget(
      PocketDesk(remote: (_) async => throw const FormatException()),
    );
    await tester.tap(find.text('Note B'));
    await tester.pumpAndSettle();
    expect(find.text('Local suggestion · repair'), findsOneWidget);
    await tester.ensureVisible(find.text('Send ID B'));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Send ID B'));
    await tester.pumpAndSettle();
    expect(find.textContaining('Unavailable.'), findsOneWidget);
    expect(find.text('Local suggestion · repair'), findsOneWidget);
  });
}

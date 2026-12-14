import 'package:material_ui/material_ui.dart';
import 'package:http/http.dart' as http;
import 'desk.dart';

const url = String.fromEnvironment('DESK_URL');

void main() => runApp(
  PocketDesk(
    remote: url.isEmpty
        ? null
        : (id) async {
            final client = http.Client();
            try {
              return await compareSample(
                client,
                Uri.parse(url),
                id,
              ).timeout(const Duration(seconds: 8));
            } finally {
              client.close();
            }
          },
  ),
);

class PocketDesk extends StatefulWidget {
  const PocketDesk({super.key, this.remote});
  final Future<String> Function(String)? remote;
  @override
  State<PocketDesk> createState() => _DeskState();
}

class _DeskState extends State<PocketDesk> {
  final text = TextEditingController(text: samples['A']);
  int generation = 0;
  String? result;
  bool busy = false;

  void changed() => setState(() {
    generation++;
    result = null;
    busy = false;
  });

  Future<void> compare(String id) async {
    final run = ++generation;
    setState(() {
      busy = true;
    });
    String value;
    try {
      value = 'Backend suggestion · ${await widget.remote!(id)}';
    } catch (_) {
      value = 'Unavailable. Keep the local review.';
    }
    if (!mounted || run != generation) return;
    setState(() {
      result = value;
      busy = false;
    });
  }

  @override
  void dispose() {
    text.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    const ink = Color(0xff123535);
    final local = classify(text.text);
    final id = eligible(text.text);
    return MaterialApp(
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        colorSchemeSeed: const Color(0xff19655b),
        scaffoldBackgroundColor: const Color(0xfff5f5ec),
      ),
      home: Scaffold(
        body: SafeArea(
          child: Center(
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 540),
              child: ListView(
                padding: const EdgeInsets.all(22),
                children: [
                  const Row(
                    children: [
                      Icon(Icons.description_outlined, color: ink),
                      SizedBox(width: 9),
                      Text(
                        'POCKET DESK',
                        style: TextStyle(
                          fontWeight: FontWeight.bold,
                          letterSpacing: 2,
                          color: ink,
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 22),
                  const Text(
                    'Review a note',
                    style: TextStyle(
                      fontSize: 32,
                      fontWeight: FontWeight.w700,
                      color: ink,
                    ),
                  ),
                  const Text('Practice notes only. Edits stay on this device.'),
                  const SizedBox(height: 12),
                  Wrap(
                    spacing: 8,
                    children: [
                      for (final key in samples.keys)
                        ChoiceChip(
                          label: Text('Note $key'),
                          selected: id == key,
                          onSelected: (_) {
                            text.text = samples[key]!;
                            changed();
                          },
                        ),
                    ],
                  ),
                  const SizedBox(height: 14),
                  TextField(
                    controller: text,
                    onChanged: (_) => changed(),
                    maxLines: 3,
                    maxLength: 300,
                    enableSuggestions: false,
                    autocorrect: false,
                    decoration: const InputDecoration(
                      labelText: 'Service note',
                      filled: true,
                      fillColor: Colors.white,
                      border: OutlineInputBorder(),
                    ),
                  ),
                  Container(
                    padding: const EdgeInsets.all(18),
                    decoration: BoxDecoration(
                      color: ink,
                      borderRadius: BorderRadius.circular(18),
                    ),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'ON DEVICE   /   ${reference(text.text)}',
                          style: const TextStyle(
                            color: Color(0xffb4e6d3),
                            fontWeight: FontWeight.bold,
                          ),
                        ),
                        const SizedBox(height: 8),
                        Text(
                          'Local suggestion · $local',
                          style: const TextStyle(
                            color: Colors.white,
                            fontSize: 19,
                            fontWeight: FontWeight.w600,
                          ),
                        ),
                        const SizedBox(height: 4),
                        const Text(
                          'For human review. No case updated.',
                          style: TextStyle(color: Colors.white),
                        ),
                      ],
                    ),
                  ),
                  const SizedBox(height: 18),
                  if (id == null)
                    const Text('Only original samples can be compared.')
                  else if (widget.remote == null)
                    const Text('Offline mode. No backend configured.')
                  else ...[
                    Text(
                      'Ask for a second opinion by sending only sample ID $id.',
                    ),
                    const SizedBox(height: 10),
                    FilledButton(
                      onPressed: busy ? null : () => compare(id),
                      child: Text(busy ? 'Checking…' : 'Send ID $id'),
                    ),
                  ],
                  if (result != null)
                    Semantics(liveRegion: true, child: Text(result!)),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}

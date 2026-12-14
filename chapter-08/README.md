# Three batch labs · Make and offline Python

Intermediate · 30–45 minutes per scenario. Use a browser, a permitted Make workspace and an isolated workbook for the optional platform steps. The local rehearsal needs only a laptop with Python 3. From the companion root run `python3 chapter-08/batches.py`. Compare expected.json. Run `python3 -m unittest discover -s tests -p test_batches.py` for six offline tests. The answers are synthetic model responses. These JSON files supply data, not scenario blueprints.

1. Planning. samples.json contains two briefs and mock titles. A missing source fact sends C-22 back for research. A complete title goes to a person. No publishing tool is connected.
2. P11. The four synthetic inquiries in leads.json are split by permission before categorization. The course interprets permission narrowly as the data owner’s authorization to process this sample through the chosen service. A favorable match does not authorize contact. Only the three permitted descriptions receive answers from answers.json. Match the four original IDs against all groups in expected.json.
3. Document intake. samples.json contains two synthetic text records and proposed fields. The check accepts plain USD strings with two decimals in this particular format. It looks for matching source strings and checks the sum. A successful check only queues review. This is a rehearsal for the more general Chapter 35 project.

Read Chapter 8 for platform configuration and the three architecture diagrams. For the planning and document labs, load only the source fields into the test sheet. For lead processing, start from the whole leads.json object in Parse JSON. Choose the requests array in the Iterator. A single large bundle usually means the list was not split. Missing IDs after aggregation usually mean the ID was not selected among the aggregated fields.

Offline runs make no calls and cost no service fees. Provider rates and Make credit usage depend on the selected connection and workload. Keep the scenario disabled until a supervised test is authorized. Limit access to the synthetic workbook and avoid collecting private correspondence. Remove schedules, hooks, copies and test connections when finished. No local data is saved by the Python program.

Exercise. Remove the answer for L-03. It should land in review. A real deployment would also need immutable batch IDs, persistent duplicate handling, authorization checks and an exception owner.

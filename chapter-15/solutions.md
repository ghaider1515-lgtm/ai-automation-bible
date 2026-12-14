# Worked answers

1. A response with HTTP 503 can fulfill the fetch promise. Check response.ok and handle an unsuccessful status before reading a prediction.
2. Type annotations disappear at runtime. A request body is external data. A guard checks values and narrows the type used below it.
3. The request ID identifies the submission within the input channel. The service generates a separate UUID for looking up the job. Matching both the original ID and the normalized text prevents a changed submission from masquerading as a retry.
4. Process memory vanishes on restart. A durable design must commit the receipt and the work request together before acknowledging acceptance.
5. Moving a CPU-heavy loop into an async function leaves it on the same thread unless it explicitly dispatches work elsewhere.

## Challenge

Use the two exact training rows “duplicate charge payment invoice” and “parcel tracking delivery delay” together. Their words do not overlap. Each intersects the eight-word query in four words. Each union has eight words. Both scores are 0.5, so two queues tie and the classifier chooses review. The classify locally test exercises this. Drop the parcel half and billing wins with 1.0. Add an unfamiliar ninth word instead and the best score falls to 4/9. Either way the rule must preserve review when evidence is inadequate.

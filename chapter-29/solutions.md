# Chapter 29 · Answer key

1. Google Cloud delivers a wrapped push request with Base64 data. The configured Azure queue supplies a message body without extra decoding. Both paths recover the same JSON bytes.
2. The producer controls job and revision. A second transport delivery may have a different message identifier.
3. The digest covers the note. Two notes may have the same label and still represent conflicting input under one key. Treat a digest as sensitive metadata.
4. A Cloud Run invoker calls the endpoint. The runtime identity accesses the bucket. Separating them prevents a caller from gaining storage rights simply because it may invoke the service.
5. Compare the whole path from submission to a durable result, including runtime plan, messages, storage operations, retained logs and any warm capacity.

Advanced extension. In a scratch copy change late parcel tracking to parcel tracking with the same revision. Both notes route to delivery, but the digests differ. The expected second write fails the equality check. Increment revision to 3 and expect reviews/J001-3.json instead. Check both results using plan in the offline tests. Never retry the conflict indefinitely.

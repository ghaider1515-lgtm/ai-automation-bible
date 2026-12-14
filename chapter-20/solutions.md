# Worked answers

1. An operating system and other applications also need memory. A model needs runtime buffers, temporary tensors and a working cache in addition to weights.
2. Count key/value heads. Groups of attention queries can reuse the same keys and values.
3. A 35 GB raw file represents about 32.6 GiB. A 32 GiB card cannot fit even that idealized payload alone.
4. Three events have two intervals between them. The rate after first output counts only later tokens.
5. A server can batch requests to complete more tokens in total while each person waits longer to join a batch or receive the next token.

## Challenge

Eight billion values at four bits occupy 4,000,000,000 bytes or approximately 3.725 GiB. For 32 layers, eight key/value heads, width 128, 8,192 positions, four sequences and two bytes per element, the cache is 4 GiB. With a hypothetical 2 GiB reserve the total is 9.725 GiB. One 4,096-token request with those dimensions needs 0.5 GiB of cache. Halving only cache precision reduces the larger example to 7.725 GiB, if supported. Test quality and actual memory before relying on that reduction.

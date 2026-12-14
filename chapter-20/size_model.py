"""Illustrative arithmetic, not a hardware compatibility guarantee."""
import argparse
import math

SIZES = (1, 3, 7, 8, 14, 32, 70)


def positive(*items):
    if not all(type(n) is int and 0 < n <= 10**15 for n in items):
        raise ValueError("supply positive integers")


# book-start math
def weight_bytes(parameters, bits):
    positive(parameters, bits)
    return (parameters * bits + 7) // 8


def kv_bytes(layers, heads, width, tokens, batch, bytes_each):
    positive(layers, heads, width, tokens, batch, bytes_each)
    return 2 * layers * heads * width * tokens * batch * bytes_each
# book-end math


def table():
    print("B params    FP32   16-bit    INT8    INT4  (GB)")
    for size in SIZES:
        cells = [weight_bytes(size*10**9,bits)/10**9 for bits in (32,16,8,4)]
        print(f"{size:8d}" + "".join(f"{n:8.1f}" for n in cells))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--size",type=int,choices=SIZES,default=8)
    parser.add_argument("--bits",type=int,choices=[32,16,8,4],default=4)
    for name, default in [("layers",32),("heads",8),("width",128),("tokens",4096),
                          ("batch",1),("bytes-each",2)]:
        parser.add_argument("--"+name,type=int,default=default)
    parser.add_argument("--reserve-gib",type=float,default=2.0)
    args = parser.parse_args()
    if not math.isfinite(args.reserve_gib) or args.reserve_gib < 0:
        parser.error("choose a finite nonnegative reserve")
    table()
    weights = weight_bytes(args.size*10**9,args.bits)
    cache = kv_bytes(args.layers,args.heads,args.width,args.tokens,args.batch,args.bytes_each)
    print(f"Weights {weights/2**30:.3f} GiB, KV {cache/2**30:.3f} GiB")
    print(f"With assumed reserve {(weights+cache)/2**30+args.reserve_gib:.3f} GiB")


if __name__ == "__main__":
    main()

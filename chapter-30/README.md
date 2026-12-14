# P22 · A private ranking API

Advanced, 40 minutes locally after setup. Use Chapter 17's verified similarity snapshot and Python 3.14 environment. The CPU test used an Apple silicon laptop with 16 GiB shared memory. Figures 30.1–30.3 show the serving layers, batch and costs. No credentials, GPU rental or Docker needed for the local trial. Run from chapter-30.

```sh
# book-start local
python -m pip install --require-hashes -r requirements.txt
python check30.py
python economics.py
# book-end local
```

check30.py creates a temporary key, launches Uvicorn on a loopback port, posts a synthetic query and two choices, then closes the server. Expect unauthorized and invalid requests to fail, then order [1, 0]. Timing will vary. The HTTP client waits up to 15 seconds. One active batch per process. A 429 means busy. Discard results on disconnect. The request timeout does not interrupt a running GPU kernel. Do not expose this teaching server publicly. From the companion root run `python -m unittest discover -s tests -p test_api30.py -v`.

## Optional GPU pilot with real charges

**Unverified on hardware.** After budget approval choose an isolated Linux x86-64 GPU VM with a compatible NVIDIA driver, Docker and NVIDIA Container Toolkit. Use a private login and no inbound API port. Check your provider's billing increment, persistent storage, networking and termination procedure before renting. Do not use a nested container offering that cannot run Docker. The lock resolves CUDA 13 libraries. Verify driver, card architecture and PyTorch support [261, 472]. Plan ample free disk for wheel downloads, layers, unpacking and logs. As a starting planning allowance use 40 GB of free disk and a GPU with 8 GiB of free memory. These are provisional allowances, not measured requirements. Check with nvidia-smi and df before proceeding.

1. On the authorized VM use a dedicated non-root account with authorized Docker access, a private project folder and Python 3.14. Follow the current NVIDIA guide to configure the Docker runtime if the approved image does not already provide one [460, 469]. Test nvidia-smi on the host and in NVIDIA’s sample container. Stop on any incompatibility.
2. Copy only chapters 17 and 30 with their public manifests and scripts into sibling folders. In chapter-17 review the model and license. Run `python prepare.py similarity` to see the exact byte total. With an approved transfer run `python prepare.py similarity --download` there, or reuse a verified cache. Use the default .models location for the following commands. Review the snapshot before any use. No real documents.
3. Back in chapter-30 generate the isolated build folder. Review the generated Dockerfile, select a trusted base image and pin its digest for repeat deployments. The example tag is mutable. Run as the same non-root user who owns the cache. The temporary token stays outside the build context.

```sh
python package30.py .build30
docker build -t book-ranker:trial .build30
umask 077
keydir=$(mktemp -d)
python -c 'import secrets; print(secrets.token_hex(32))' > "$keydir/key"
models=$(cd ../chapter-17/.models && pwd)
docker run --detach --name book-rank --network none \
  --gpus device=0 --read-only --tmpfs /tmp:rw,size=256m \
  --user "$(id -u):$(id -g)" --cap-drop ALL \
  --security-opt no-new-privileges \
  --mount "type=bind,src=$models,dst=/models,readonly" \
  --mount "type=bind,src=$keydir/key,dst=/run/key,readonly" \
  book-ranker:trial
docker logs book-rank
```

4. Wait for the server startup message. The API is accessible only from within this network namespace. The test client reads the mounted token file.

```sh
docker exec book-rank python ask30.py
nvidia-smi
```

Expect status 200 and the second item before the first. If CUDA is unavailable, inspect device access and the runtime version. If verification fails, compare the mounted cache with the Chapter 17 manifest. Check UID permissions on the key and weights. Never work around a failed check by enabling model downloads inside the server. Record billed duration, disk, idle minutes, latency and completed results. The fictional worksheet charges $2.00 for 800 results, or $0.0025 each. Substitute actual provider terms.

5. End the trial. Check that book-rank is your disposable container, then run `docker stop --signal SIGINT book-rank` and `docker container rm book-rank`. Remove the dedicated token file and private temporary directory. Remove only your own trial image and build directory. Check for cached layers. Terminate the rented VM using the provider’s controls and verify billing status. Review volumes, snapshots, public addresses and storage separately. Delete only authorized trial data. Confirm no replacement instances or recurring jobs remain. The shared Chapter 17 model cache may be needed by other labs.

Production improvements include a private gateway with HTTPS, per-client identity, rate limits, isolated queues, redacted metrics, an admission deadline and health checks. Neither a static token nor loopback tests establish a production boundary. See solutions.md for the cost and capacity exercise.

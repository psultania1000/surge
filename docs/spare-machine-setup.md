# Setting up the spare machine

Ubuntu Server LTS is the better choice, because Windows uses a large share of the 8 GB. Windows with WSL2 also works.

> **Installing Ubuntu erases the disk you choose.** Back up anything you need from both drives first.

## 1. Check the hardware

```bash
lscpu | grep -E 'Model name|^CPU\(s\)'
free -h
lsblk -o NAME,SIZE,ROTA,MODEL,MOUNTPOINTS
lspci | grep -i nvidia
```

In the `ROTA` column, `0` is the SSD and `1` is the hard disk. Note the CPU and SSD size, because every stress test report needs them.

## 2. Install Docker

Follow the [official Ubuntu instructions](https://docs.docker.com/engine/install/ubuntu/), then check it:

```bash
docker run --rm hello-world
```

## 3. Put heavy data on the hard disk

Mount the hard disk, for example at `/srv/hdd`, then create folders owned by the users inside the containers (Kafka is 1000, Loki is 10001):

```bash
sudo install -d -o 1000 -g 1000 /srv/hdd/kafka
```

```bash
sudo install -d -o 10001 -g 10001 /srv/hdd/loki
```

Add these lines to `.env`. PostgreSQL stays in a Docker volume on the SSD.

```
KAFKA_DATA=/srv/hdd/kafka
LOKI_DATA=/srv/hdd/loki
```

## 4. Connect to it

Use a network cable for stress tests, since Wi-Fi would limit the results.

Install [Tailscale](https://tailscale.com/download) on this machine and the Mac for private access. Don't open any ports on your router.

Only the store API can be reached from other computers, and only if you add this machine's address to `.env`:

```
BIND_ADDRESS=192.168.1.50
```

Docker's published ports bypass the `ufw` firewall, so this setting is what controls access. To see Grafana from the Mac, use an SSH tunnel:

```bash
ssh -L 3001:localhost:3001 you@spare-machine
```

## 5. Start and measure

```bash
make up
```

```bash
make memory
```

From the Mac, run the smoke test over the cable:

```bash
BASE_URL=http://192.168.1.50:8080 make smoke
```

## 6. Try the GPU

The GTX 1050 is an older card and recent NVIDIA drivers drop support for it. Let Ubuntu suggest one, and check that the card is listed as supported before upgrading later:

```bash
ubuntu-drivers devices
```

After installing the suggested driver and restarting, `nvidia-smi` should show the card. Then install [Ollama](https://ollama.com/download/linux), choose a model of about 3B parameters that takes under 3 GB, and measure it:

```bash
ollama run MODEL --verbose "Summarise this ticket: my order is stuck on processing."
```

Write down the `eval rate`, in tokens per second. `ollama ps` should say `100% GPU`. If part of it runs on the CPU, use a smaller model.

## Results

| Measure | Value |
| :-- | :-- |
| CPU | |
| SSD size | |
| Memory used by the stack, idle | |
| Memory used during `make smoke` | |
| Model and tokens per second | |

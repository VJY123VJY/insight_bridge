# InsightCore Bridge – Production Hardening & Adaptive Transmission

### Overview
This project simulates a secure and intelligent event transmission bridge with:


### 🧩 Setup
```bash
pip install -r requirements.txt
cp .env.example .env

# InsightCore Bridge – Production Hardening & Adaptive Transmission

Overview
--------
This project simulates a secure and intelligent event transmission bridge with:

- Auth token-based header support
- Environment variable configuration (.env)
- Event batching (by size or time)
- Exponential backoff retry logic (no external lib)
- Adaptive transmission frequency (based on network feedback)

Setup
-----
1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Copy the example .env and adjust values if needed:

```bash
cp .env.example .env
```

Quick run (local receiver + client)
----------------------------------
1. Start the demo receiver in one terminal (dev server):

```bash
python demo_receiver.py
```

2. In another terminal, send a quick batch using the helper in `main.py`:

```bash
python -c "from main import send_batch; send_batch([{'demo':'hello'}])"
```

Demo runner (recommended for recording)
-------------------------------------
There is a small demo runner that exercises both batch and adaptive modes. Use it to create a short recording:

```bash
# batch mode: creates events and flushes in background
python demo_run.py --mode batch --events 25 --interval 0.3

# adaptive mode: transmitter adjusts send frequency based on failures/latency
python demo_run.py --mode adaptive --events 12
```

Batching & adaptive modes
-------------------------
- Configure `MODE` in `.env` (default `batch`).
- `BATCH_SIZE` and `TIME_WINDOW` control when buffered events are flushed.
- The `batch_manager.BatchManager` performs non-blocking flushes (background timer + async send).
- `adaptive_logic.AdaptiveTransmitter` provides a simple send-frequency controller (prototype).

Notes & next steps
------------------
- The README is intentionally compact; I can extend it with step-by-step demo instructions, example curl commands, and the PR checklist.

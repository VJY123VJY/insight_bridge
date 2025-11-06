import time
import itertools
import argparse
from batch_manager import BatchManager
from adaptive_logic import AdaptiveTransmitter


def event_generator(prefix='evt'):
    i = 1
    while True:
        yield {"id": i, "payload": f"{prefix}-{i}"}
        i += 1


from env_config import TIME_WINDOW


def run_batch_mode(num_events=20, interval=0.5):
    bm = BatchManager()
    gen = event_generator('batch')
    for _ in range(num_events):
        ev = next(gen)
        bm.add_event(ev)
        print('Added event', ev)
        time.sleep(interval)

    # allow time for background flusher to send (wait at least one TIME_WINDOW)
    wait = max(3, TIME_WINDOW + 2)
    print(f'Waiting {wait}s for background flush...')
    time.sleep(wait)
    # ensure final flush and stop background thread
    bm.flush()
    bm.stop()


def run_adaptive_mode(num_events=10):
    tx = AdaptiveTransmitter()
    gen = event_generator('adaptive')
    tx.run(gen, iterations=num_events)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--mode', choices=['batch','adaptive'], default='batch')
    parser.add_argument('--events', type=int, default=20)
    parser.add_argument('--interval', type=float, default=0.5)
    args = parser.parse_args()

    if args.mode == 'batch':
        run_batch_mode(num_events=args.events, interval=args.interval)
    else:
        run_adaptive_mode(num_events=args.events)

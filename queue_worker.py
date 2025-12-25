from queue import Queue
from sem_results_scraper import SemesterResultsScraper
from email_service import send_result_email

roll_queue = Queue()
processed_rolls = set()
queued_rolls = set()


def worker():
    while True:
        roll = roll_queue.get()

        # remove from queued set when picked
        queued_rolls.discard(roll)

        if roll in processed_rolls:
            print(f"⚠️ {roll} already processed, skipping")
            roll_queue.task_done()
            continue

        try:
            print(f"🔄 Processing {roll}")
            scraper = SemesterResultsScraper(roll)
            result = scraper.get_marks()
            send_result_email(result)
            processed_rolls.add(roll)
            print(f"✅ Completed {roll}")
        except Exception as e:
            print(f"❌ Error processing {roll}: {e}")
        finally:
            roll_queue.task_done()
